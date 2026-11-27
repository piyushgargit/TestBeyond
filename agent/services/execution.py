"""Persisted, safe Playwright execution service.

Generated tests remain untrusted: only statically validated, explicitly approved
scripts inside the configured automation directory are eligible for execution.
"""
import json
import hashlib
import logging
import os
import subprocess
import threading
import uuid
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import urlsplit
from sqlalchemy import or_, update

from agent.config import settings
from agent.database import SessionLocal, UserStory, AuditLog, ExecutionRun, TestExecutionResult, GeneratedScript, TestCase, FailureAnalysis, BugMapping, Notification
from agent.services.failure_analysis import analyze_failure, assertion_values, should_revoke_script_approval
from agent.services.script_versions import authorized_version
from agent.services.application_context import load_application_context

logger = logging.getLogger(__name__)
_workers = {}
# A single application process shares one configured test target. Serialize
# runs so independent stories cannot race over shared demo inventory.
_run_lock = threading.Lock()


def validate_execution_target(base_url: str, environment: str, trusted_urls: str = "") -> Optional[str]:
    """Fail closed unless the configured target is a local or explicitly trusted test URL."""
    env = (environment or '').strip().lower()
    if not env or env == 'unapproved' or env.startswith('prod'):
        return 'An approved non-production test environment is required.'
    def canonical(value):
        try:
            url = urlsplit(value.strip())
            if url.scheme.lower() not in ('http','https') or not url.hostname or url.username or url.password or url.query or url.fragment:
                return None
            port = url.port or (443 if url.scheme.lower() == 'https' else 80)
            return (url.scheme.lower(), url.hostname.lower(), port, url.path.rstrip('/'))
        except ValueError:
            return None
    target = canonical(base_url or '')
    if not target:return 'A valid test base URL without credentials, query or fragment is required.'
    if any(label in ('prod','production') for label in target[1].split('.')):
        return 'A production-labelled host is not an eligible test target.'
    if target[1] in ('127.0.0.1','::1','localhost'):return None
    trusted = {canonical(item) for item in (trusted_urls or '').split(',') if item.strip()}
    if target not in trusted:return 'The non-loopback test URL is not in the explicitly trusted test-target list.'
    return None


def _execution_now() -> datetime:
    """Return a SQLite-safe UTC timestamp (SQLite does not round-trip tzinfo)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _notify(db, event_type: str, title: str, message: str, *, severity: str = "info", story_id=None, run_id=None, defect_mapping_id=None):
    db.add(Notification(event_type=event_type, title=title, message=message, severity=severity,
                        story_id=story_id, execution_run_id=run_id, defect_mapping_id=defect_mapping_id))


class PlaywrightExecutionService:
    def queue(self, story_id: Optional[int], execution_type: str, script_ids: Optional[Iterable[int]] = None) -> int:
        db = SessionLocal()
        try:
            run = ExecutionRun(run_key=uuid.uuid4().hex, story_id=story_id, execution_type=execution_type,
                               status="Queued", browser=settings.PLAYWRIGHT_BROWSER, environment=settings.TEST_ENVIRONMENT)
            db.add(run); db.flush()
            _notify(db, "EXECUTION_QUEUED", f"{execution_type.title()} execution queued",
                    f"Execution run {run.id} is queued for story {story_id or 'all approved scripts'}.", story_id=story_id, run_id=run.id)
            db.commit(); db.refresh(run)
            thread = threading.Thread(target=self._run, args=(run.id, list(script_ids or [])), daemon=True)
            _workers[run.id] = thread; thread.start()
            return run.id
        finally: db.close()

    def _eligible_scripts(self, db, story_id, execution_type, script_ids):
        # Validation checks static quality; explicit approval is always required
        # before a script can drive a browser in any execution mode.
        if execution_type not in ('STORY', 'MANUAL', 'RERUN', 'REGRESSION'):
            return []
        q = db.query(GeneratedScript).filter(
            GeneratedScript.validation_status == "VALIDATED",
            GeneratedScript.approval_status == "APPROVED",
        )
        if execution_type in ("STORY", "MANUAL", "RERUN"):
            q = q.filter(GeneratedScript.story_id == story_id)
        elif execution_type == "REGRESSION":
            # The application context defines the suite; unrelated tracked
            # stories must never silently become part of its regression run.
            configured=load_application_context().get('regression_story_ids', [])
            if not isinstance(configured,list) or not configured or any(type(value) is not int for value in configured):
                return []
            q=q.filter(GeneratedScript.story_id.in_(configured))
        if script_ids:
            q = q.filter(GeneratedScript.id.in_(script_ids))
        return q.all()

    def _run(self, run_id: int, script_ids: list):
        with _run_lock:
            return self._run_once(run_id, script_ids)

    def _run_once(self, run_id: int, script_ids: list):
        db = SessionLocal()
        staged_paths = []
        try:
            run = db.get(ExecutionRun, run_id)
            if not run: return
            claimed=db.execute(update(ExecutionRun).where(ExecutionRun.id==run_id,ExecutionRun.status=='Queued',
                or_(ExecutionRun.cancel_requested==0,ExecutionRun.cancel_requested.is_(None))).values(status='Running',started_at=_execution_now()).execution_options(synchronize_session=False))
            if claimed.rowcount!=1:db.rollback();return
            _notify(db, 'EXECUTION_STARTED', f'{run.execution_type.title()} execution started',
                    f'Execution run {run.id} started for story {run.story_id or "the configured regression scope"}.',
                    story_id=run.story_id, run_id=run.id)
            db.commit();db.refresh(run)
            scripts = self._eligible_scripts(db, run.story_id, run.execution_type, script_ids)
            if not scripts:
                run.status = "Blocked"; run.error_message = "No approved, validated automation scripts were eligible for execution."
                run.ended_at = _execution_now()
                _notify(db, "EXECUTION_BLOCKED", "Execution blocked", run.error_message, severity="warning", story_id=run.story_id, run_id=run.id)
                db.commit(); return
            root = settings.get_playwright_dir().resolve()
            target_error = validate_execution_target(settings.TEST_BASE_URL, settings.TEST_ENVIRONMENT, settings.TRUSTED_TEST_BASE_URLS)
            if target_error:
                run.status = "Blocked"; run.error_message = target_error
                run.ended_at = _execution_now()
                _notify(db, "EXECUTION_BLOCKED", "Execution blocked", run.error_message, severity="warning", story_id=run.story_id, run_id=run.id)
                db.commit(); return
            safe_paths = []
            selected_versions = {}
            staged_hashes = {}
            for script in scripts:
                path = settings.resolve_relocated_path(script.file_path, root=root)
                if path is None or root not in path.parents or not path.is_file():
                    logger.warning("Rejected unsafe script path: %s", path); continue
                try:
                    version = authorized_version(db, script, path.read_text(encoding="utf-8"))
                except (OSError, UnicodeError):
                    logger.warning("Could not read script for authorization: %s", path); continue
                if not version:
                    logger.warning("Rejected script without matching version-specific approval: %s", script.id); continue
                # Keep the same parent so existing relative imports resolve, but
                # run a private copy of the approved bytes rather than the mutable
                # original. NamedTemporaryFile reserves an unpredictable name.
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", suffix=".spec.ts", prefix="qa-agent-run-", dir=path.parent, delete=False) as staged:
                    staged.write(version.content)
                    staged_path = Path(staged.name).resolve()
                staged_paths.append(staged_path)
                selected_versions[script.id] = version.id
                staged_hashes[staged_path] = version.content_hash
                safe_paths.append((script, staged_path))
            if not safe_paths:
                run.status = "Infrastructure Error"; run.error_message = "No allowed script paths found."; run.ended_at = _execution_now()
                _notify(db, "EXECUTION_ERROR", "Execution infrastructure error", run.error_message, severity="error", story_id=run.story_id, run_id=run.id)
                db.commit(); return
            run.selected_cases = len({s.test_case_id for s, _ in safe_paths if s.test_case_id is not None})
            db.commit()
            playwright_cli = root / "node_modules" / ".bin" / ("playwright.cmd" if os.name == "nt" else "playwright")
            if not playwright_cli.is_file():
                run.status = "Infrastructure Error"
                run.error_message = f"Project-local Playwright CLI was not found at {playwright_cli}."
                run.ended_at = _execution_now()
                _notify(db, "EXECUTION_ERROR", "Execution infrastructure error", run.error_message,
                        severity="error", story_id=run.story_id, run_id=run.id)
                db.commit(); return
            # Keep reporter output outside Playwright's configured test-results
            # directory; the HTML reporter refuses nested output directories.
            artifact_dir = root / "execution-artifacts" / f"run-{run.run_key}"; artifact_dir.mkdir(parents=True, exist_ok=True)
            result_json = artifact_dir / "results.json"
            # Do not depend on the Flask process inheriting npm/npx in PATH.  This is
            # the lockfile-installed CLI used by the verified local smoke test.
            # Playwright interprets test arguments as regular expressions against
            # absolute paths.  Use forward-slash absolute paths so Windows path
            # separators are not treated as regex escapes.
            cmd = [str(playwright_cli), "test", *[p.as_posix() for _, p in safe_paths],
                   "--project", settings.PLAYWRIGHT_BROWSER, "--reporter", "json,html",
                   "--output", str(artifact_dir / "test-output"),
                   "--workers", str(max(1, settings.PLAYWRIGHT_WORKERS)), "--retries", str(max(0, settings.PLAYWRIGHT_RETRIES))]
            env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "USERPROFILE", "HOMEDRIVE", "HOMEPATH") if key in os.environ}
            # Flask may be started from a persistent Windows terminal whose PATH
            # does not contain Node.  The project-local .cmd launcher still needs
            # node.exe, so expose the verified system Node directory only to it.
            node_dir = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs"
            if (node_dir / "node.exe").is_file():
                env["PATH"] = str(node_dir) + os.pathsep + env.get("PATH", "")
            env.update({"TEST_BASE_URL": settings.TEST_BASE_URL, "CI": "1", "QA_AGENT_STAGED_RUN": "1", "PLAYWRIGHT_BROWSERS_PATH": str(settings.get_playwright_browsers_path()), "PLAYWRIGHT_HTML_OUTPUT_DIR": str(artifact_dir / "html-report"), "PLAYWRIGHT_JSON_OUTPUT_FILE": str(result_json)})
            # Deliberately do not pass ambient credentials/secrets to untrusted generated scripts.
            proc = subprocess.run(cmd, cwd=str(root), env=env, capture_output=True, text=True,
                                  timeout=max(5, settings.PLAYWRIGHT_TIMEOUT_MS // 1000 * max(1, len(safe_paths))))
            for staged_path, expected_hash in staged_hashes.items():
                if not staged_path.is_file() or hashlib.sha256(staged_path.read_bytes()).hexdigest() != expected_hash:
                    raise ValueError(f"Staged script changed during execution: {staged_path.name}")
            self._persist_results(db, run, safe_paths, result_json, artifact_dir, proc, selected_versions)
        except subprocess.TimeoutExpired:
            db.rollback()
            run = db.get(ExecutionRun, run_id); run.status = "Timed Out"; run.error_message = "Playwright process exceeded configured timeout."; run.ended_at = _execution_now()
            _notify(db, "EXECUTION_ERROR", "Execution timed out", run.error_message, severity="error", story_id=run.story_id, run_id=run.id)
            db.commit()
        except Exception as exc:
            logger.exception("Execution failed")
            # Discard partially parsed results and proposals before recording
            # the worker error; never commit an incomplete report as evidence.
            db.rollback()
            run = db.get(ExecutionRun, run_id); run.status = "Infrastructure Error"; run.error_message = str(exc); run.ended_at = _execution_now()
            _notify(db, "EXECUTION_ERROR", "Execution infrastructure error", run.error_message, severity="error", story_id=run.story_id, run_id=run.id)
            db.commit()
        finally:
            for staged_path in staged_paths:
                try:
                    staged_path.unlink(missing_ok=True)
                except OSError:
                    logger.exception("Could not remove staged execution file %s", staged_path)
            try:
                current=db.get(ExecutionRun,run_id)
                if current and current.status not in ('Queued','Running'):
                    from agent.services.execution_explanations import persist_execution_explanation
                    persist_execution_explanation(db,run_id)
            except Exception:
                db.rollback()
                logger.exception('Could not persist explanation for execution %s',run_id)
            _workers.pop(run_id, None); db.close()

    def _persist_results(self, db, run, scripts, result_json, artifact_dir, proc, selected_versions=None):
        report = json.loads(result_json.read_text(encoding="utf-8")) if result_json.is_file() else {}
        specs = report.get("suites", [])
        flattened = []
        def visit(items):
            for item in items:
                if item.get("specs"): flattened.extend(item["specs"])
                visit(item.get("suites", []))
        visit(specs)
        if not flattened:
            run.total_tests = run.passed_tests = run.failed_tests = run.skipped_tests = 0
            run.status = "Infrastructure Error"
            run.error_message = (proc.stderr or proc.stdout or "Playwright produced no test results.")[-4000:]
            run.report_path = str(artifact_dir)
            run.ended_at = _execution_now()
            run.duration_ms = int((run.ended_at-run.started_at).total_seconds()*1000) if run.started_at else None
            _notify(db, "EXECUTION_ERROR", "Execution infrastructure error",
                    run.error_message, severity="error",
                    story_id=run.story_id, run_id=run.id)
            db.commit()
            return
        # Reporter file paths can be absolute or relative to the test directory.
        # Do not associate an unrecognized test with an arbitrary first script.
        by_path = {str(path.resolve()).replace('\\', '/').lower(): script for script, path in scripts}
        by_name = {}
        for script, path in scripts:
            by_name.setdefault(path.name.lower(), []).append(script)
        for spec in flattened:
            tests = spec.get("tests", [])
            for test in tests:
                results = test.get("results", []); final = results[-1] if results else {}
                status = {"passed":"Passed", "failed":"Failed", "skipped":"Skipped", "timedOut":"Timed Out"}.get(final.get("status"), "Failed")
                reported_file = str(spec.get("file") or "").replace('\\', '/')
                script = by_path.get(reported_file.lower())
                if script is None:
                    matches = by_name.get(reported_file.rsplit('/', 1)[-1].lower(), [])
                    script = matches[0] if len(matches) == 1 else None
                if script is None:
                    raise ValueError(f"Cannot uniquely associate Playwright result with an approved script: {reported_file}")
                case = db.get(TestCase, script.test_case_id)
                screenshot = trace = None
                for attachment in final.get("attachments", []):
                    raw_path = attachment.get("path")
                    if not raw_path:
                        continue
                    candidate = Path(raw_path)
                    if not candidate.is_absolute():
                        candidate = settings.get_playwright_dir().resolve() / candidate
                    candidate = candidate.resolve()
                    if artifact_dir.resolve() not in candidate.parents or not candidate.is_file():
                        continue
                    name = str(attachment.get("name", "")).lower()
                    if name == "screenshot" and candidate.suffix.lower() == ".png": screenshot = str(candidate)
                    if name == "trace" and candidate.suffix.lower() == ".zip": trace = str(candidate)
                error_message=(final.get("error") or {}).get("message")
                expected,actual=assertion_values(error_message)
                db.add(TestExecutionResult(execution_run_id=run.id, story_id=script.story_id, test_case_id=script.test_case_id,
                    script_version_id=(selected_versions or {}).get(script.id),
                    screenshot_path=screenshot, trace_path=trace,
                    ado_test_case_id=case.ado_test_case_id if case else None, test_title=spec.get("title"), script_path=script.file_path,
                    status=status, duration_ms=final.get("duration"), error_message=error_message,expected_result=expected,actual_result=actual,
                    stack_trace=(final.get("error") or {}).get("stack"), retry_count=max(0, len(results)-1)))
        db.flush()
        rows = db.query(TestExecutionResult).filter_by(execution_run_id=run.id).all()
        for row in rows:
            if row.status in ("Failed", "Timed Out"):
                analysis = analyze_failure(row.error_message or "", row.stack_trace or "", retry_count=row.retry_count or 0)
                if row.status == "Failed":
                    db.add(FailureAnalysis(result_id=row.id, category=analysis["category"], summary=analysis["summary"],
                        probable_root_cause=analysis["probable_root_cause"], supporting_evidence=analysis["supporting_evidence"],
                        severity=analysis["severity"], priority=analysis["priority"], recommended_action=analysis["recommended_action"],
                        bug_recommended=int(analysis["bug_recommended"]), requires_manual_review=int(analysis["requires_manual_review"]), raw_json=json.dumps(analysis)))
                from agent.services.approval_policy import revoke_policy_approval_on_failure
                if should_revoke_script_approval(analysis["category"]):
                    revoke_policy_approval_on_failure(
                        db,
                        row.script_version_id,
                        reason=f"Automation review required after {analysis['category']}.",
                        failure_category=analysis["category"],
                    )
                else:
                    db.add(AuditLog(
                        work_item_id=row.story_id,
                        stage="AUTOMATION_POLICY_DECISION",
                        status="APPROVAL_PRESERVED",
                        message=json.dumps({
                            "script_version_id": row.script_version_id,
                            "execution_run_id": run.id,
                            "failure_category": analysis["category"],
                            "reason": "Existing script approval preserved; failure is an application/environment/infrastructure issue rather than an automation defect.",
                        }),
                    ))
                if row.status == "Failed" and analysis["bug_recommended"]:
                    from agent.azure_devops.bugs import failure_fingerprint
                    from agent.services.defect_builder import generate_business_impact, generate_defect_title
                    fp=failure_fingerprint(row.test_title or "Failed test", analysis["category"], row.error_message or "")
                    if not db.query(BugMapping).filter_by(fingerprint=fp).first():
                        case=db.get(TestCase,row.test_case_id) if row.test_case_id else None
                        story=db.get(UserStory,row.story_id) if row.story_id else None
                        try:steps=json.loads(case.steps_json) if case else []
                        except (ValueError,TypeError):steps=[]
                        reproduction='\n'.join(f"{index}. {step.get('action','')}" for index,step in enumerate(steps,1) if isinstance(step,dict))
                        defect_title=generate_defect_title(test_title=row.test_title,expected_text=row.expected_result,actual_text=row.actual_result,error_message=row.error_message,category=analysis["category"])
                        business_impact=generate_business_impact(case=case,story=story,expected_text=row.expected_result,actual_text=row.actual_result)
                        proposal=BugMapping(fingerprint=fp, story_id=row.story_id, test_case_id=row.test_case_id, execution_run_id=run.id, result_id=row.id, title=defect_title, severity=analysis["severity"], priority=analysis["priority"], status="PENDING_APPROVAL",
                            proposal_description=case.description if case else None,reproduction_steps=reproduction or None,
                            business_impact=business_impact,expected_text=row.expected_result,actual_text=row.actual_result)
                        db.add(proposal);db.flush()
                        _notify(db, 'DEFECT_PROPOSED', 'Defect proposal awaiting review',
                                f'Run {run.id} produced a potential application defect for {defect_title}. Human review is required.',
                                severity='warning',story_id=row.story_id,run_id=run.id,defect_mapping_id=proposal.id)
        run.total_tests=len(rows); run.passed_tests=sum(x.status=="Passed" for x in rows); run.failed_tests=sum(x.status in {"Failed", "Timed Out"} for x in rows)
        run.skipped_tests=sum(x.status=="Skipped" for x in rows); run.report_path=str(artifact_dir)
        # Skips are not passes: an all-skipped suite provides no execution
        # evidence even if Playwright exits with code zero.
        if run.passed_tests == 0 and run.failed_tests == 0:
            run.status = "Blocked"
            run.error_message = "No tests executed; all reported tests were skipped."
        else:
            run.status = "Passed" if run.failed_tests == 0 and proc.returncode == 0 else "Failed"
        run.ended_at=_execution_now(); run.duration_ms=int((run.ended_at-run.started_at).total_seconds()*1000) if run.started_at else None
        _notify(db, "EXECUTION_COMPLETED", f"{run.execution_type.title()} execution {run.status.lower()}",
                f"Run {run.id}: {run.passed_tests} passed, {run.failed_tests} failed, {run.skipped_tests} skipped.",
                severity="success" if run.status == "Passed" else "error", story_id=run.story_id, run_id=run.id)
        db.commit()

    def cancel(self, run_id: int) -> bool:
        db=SessionLocal()
        try:
            # The current synchronous subprocess cannot be safely interrupted.
            # Only cancel a run before the worker has atomically claimed it.
            claimed=db.execute(update(ExecutionRun).where(ExecutionRun.id==run_id,ExecutionRun.status=='Queued')
                .values(cancel_requested=1,status='Cancelled',ended_at=_execution_now()).execution_options(synchronize_session=False))
            db.commit();return claimed.rowcount==1
        finally: db.close()

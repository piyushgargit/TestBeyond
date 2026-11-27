# -*- coding: utf-8 -*-
"""
Dashboard Web and API Blueprint.
Provides lifecycle visibility into Azure DevOps stories, test cases, and generated Playwright scripts.
STRICTLY GENERATION VISIBILITY - NO TEST EXECUTION METRICS.
"""

from datetime import datetime, timezone
import json
import logging
import hmac
import hashlib
import difflib
import html
import re
from pathlib import Path
from typing import Dict, Any, List
from urllib.parse import urlsplit
from sqlalchemy import update

from flask import Blueprint, abort, render_template, jsonify, request, send_file, url_for

from agent.config import BASE_DIR, settings
from agent.database import SessionLocal, UserStory, TestCase, GeneratedScript, ScriptVersion, ScriptVersionApproval, ScriptVersionValidation, RecoveredScriptSource, AuditLog, ExecutionRun, ExecutionExplanation, TestExecutionResult, FailureAnalysis, BugMapping, DefectApprovalAudit, Notification, LLMConfiguration, ExecutionSetting, WebhookEvent
from agent.services.script_versions import approve_current_version, record_current_validation, restore_script_version, review_current_version, shared_demo_safety_issue, _version_validated, authorized_version
from agent.services.code_validator import TypeScriptValidator
from agent.services.orchestrator import WorkflowOrchestrator
from agent.services.execution import PlaywrightExecutionService, validate_execution_target
from agent.services.llm_provider import LLMProvider, LLMProviderError, validate_endpoint
from agent.services.execution_reporting import summarize_execution
from agent.services.application_context import load_application_context
from agent.services.defect_builder import compose_defect_report, strip_ansi, validate_bug_payload
from agent.services.approval_policy import (
    apply_configured_policy,
    authorization_source_for_version,
    current_policy,
    evaluate_scope_read_only,
    reconcile_policy_approvals,
    set_policy,
    set_version_attestation,
    _verified_isolated_report,
    collect_policy_evidence,
    evaluate_approval_policy,
)
from agent.services.quality_evaluation import evaluate_script_version_quality

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.before_request
def protect_public_dashboard():
    """Keep dashboard administration local when Flask is reached through ngrok."""
    forwarded = request.headers.get("X-Forwarded-For")
    is_public_host = "ngrok-free.dev" in request.host.lower()
    if forwarded or is_public_host or request.remote_addr not in ("127.0.0.1", "::1"):
        supplied = request.headers.get("X-Dashboard-Token", "")
        if not settings.DASHBOARD_ACCESS_TOKEN or not hmac.compare_digest(supplied, settings.DASHBOARD_ACCESS_TOKEN):
            return jsonify({"error": "Dashboard is available only on localhost."}), 403


@dashboard_bp.route("/", methods=["GET"])
def index():
    """Render the TestBeyond Lifecycle Dashboard."""
    return render_template("dashboard.html", settings=settings)


@dashboard_bp.route("/api/dashboard/stats", methods=["GET"])
def get_stats():
    """Return KPI metrics for the header cards."""
    db = SessionLocal()
    try:
        total_stories = db.query(UserStory).count()
        total_test_cases = db.query(TestCase).count()
        total_scripts_generated = db.query(GeneratedScript).count()
        scripts=db.query(GeneratedScript).all()
        total_scripts_validated=0
        for script in scripts:
            version=db.get(ScriptVersion,script.current_version_id) if script.current_version_id else None
            if version and version.script_id==script.id and _version_validated(db,version) and script.validation_status=='VALIDATED':
                total_scripts_validated+=1
        total_blocked_cases = (
            db.query(TestCase)
            .filter(TestCase.feasibility_status.in_(["Automation Blocked", "Requires Test Data", "Requires Additional Information", "Requires Application Access"]))
            .count()
        )
        total_automatable = (
            db.query(TestCase)
            .filter(TestCase.feasibility_status.in_(["Automatable", "Automation Ready", "Automation Generated"]))
            .count()
        )
        runs = db.query(ExecutionRun).all()
        results = db.query(TestExecutionResult).all()
        passed = sum(r.status == "Passed" for r in results); failed = sum(r.status in ("Failed","Timed Out") for r in results)

        return jsonify(
            {
                "total_stories": total_stories,
                "total_test_cases": total_test_cases,
                "total_scripts_generated": total_scripts_generated,
                "total_scripts_validated": total_scripts_validated,
                "total_blocked_cases": total_blocked_cases,
                "total_automatable": total_automatable,
                "total_execution_runs": len(runs), "total_executed_tests": len(results),
                "passed_tests": passed, "failed_tests": failed,
                "skipped_tests": sum(r.status == "Skipped" for r in results),
                "blocked_tests": sum(r.status == "Blocked" for r in results),
                "pass_percentage": round((passed / (passed + failed) * 100), 2) if passed + failed else None,
                "total_regression_runs": sum(r.execution_type == "REGRESSION" for r in runs),
                "total_bugs_created": db.query(BugMapping).filter(BugMapping.ado_bug_id.isnot(None)).count(),
                "manual_review_tests": db.query(TestCase).filter(TestCase.feasibility_status.in_(["Manual Review Required", "Automation Blocked"])).count(),
            }
        )
    finally:
        db.close()


_LIVE_ADO_META_CACHE: Dict[int, Dict[str, Any]] = {}


def _ado_html_to_text(raw: Any) -> str:
    """Convert Azure DevOps HTML fields into safe, readable plain text."""
    text = str(raw or "").strip()
    if not text:
        return ""
    text = re.sub(r"(?i)<\s*br\s*/?\s*>", "\n", text)
    text = re.sub(r"(?i)</\s*(?:p|div|li|tr|h[1-6])\s*>", "\n", text)
    text = re.sub(r"(?i)<\s*li[^>]*>", "• ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def _extract_story_metadata_from_webhooks(db, story_id: int) -> Dict[str, Any]:
    """Read latest persisted webhook metadata for a story without contacting ADO."""
    events = (
        db.query(WebhookEvent)
        .filter(WebhookEvent.work_item_id == story_id, WebhookEvent.payload_json.isnot(None))
        .order_by(WebhookEvent.id.desc())
        .limit(15)
        .all()
    )
    out: Dict[str, Any] = {
        "description": "",
        "acceptance_criteria": "",
        "area_path": "",
        "iteration_path": "",
        "tags": "",
        "latest_webhook_rev": None,
        "latest_webhook_column": None,
        "latest_webhook_state": None,
        "latest_webhook_at": None,
    }
    for ev in events:
        try:
            payload = json.loads(ev.payload_json or "{}")
        except (TypeError, ValueError):
            continue
        res = payload.get("resource") or {}
        rev_obj = res.get("revision") or {}
        fields = rev_obj.get("fields") or res.get("fields") or {}
        if not isinstance(fields, dict):
            fields = {}
        if out["latest_webhook_at"] is None:
            raw_rev = rev_obj.get("rev") or res.get("rev")
            col_val = fields.get("System.BoardColumn")
            if isinstance(col_val, dict):
                col_val = col_val.get("newValue")
            state_val = fields.get("System.State")
            if isinstance(state_val, dict):
                state_val = state_val.get("newValue")
            out["latest_webhook_rev"] = int(raw_rev) if isinstance(raw_rev, int) else None
            out["latest_webhook_column"] = str(col_val) if col_val else ev.board_column
            out["latest_webhook_state"] = str(state_val) if state_val else None
            out["latest_webhook_at"] = ev.created_at.isoformat() if ev.created_at else None
        if not fields or (out["description"] and out["acceptance_criteria"]):
            continue
        desc = _ado_html_to_text(fields.get("System.Description"))
        ac = _ado_html_to_text(fields.get("Microsoft.VSTS.Common.AcceptanceCriteria"))
        if desc and not out["description"]:
            out["description"] = desc
        if ac and not out["acceptance_criteria"]:
            out["acceptance_criteria"] = ac
        if not out["area_path"] and fields.get("System.AreaPath"):
            out["area_path"] = str(fields.get("System.AreaPath") or "")
        if not out["iteration_path"] and fields.get("System.IterationPath"):
            out["iteration_path"] = str(fields.get("System.IterationPath") or "")
        if not out["tags"] and fields.get("System.Tags"):
            out["tags"] = str(fields.get("System.Tags") or "")
    return out


def _story_stage_info(db, story: UserStory) -> Dict[str, Any]:
    """Distinguish active execution queue state from historical workflow stages."""
    stage = story.current_stage or "TRACKED"
    synced_iso = story.updated_at.isoformat() if story.updated_at else None
    active_run = (
        db.query(ExecutionRun)
        .filter(ExecutionRun.story_id == story.work_item_id, ExecutionRun.status.in_(["Queued", "Running"]))
        .order_by(ExecutionRun.id.desc())
        .first()
    )
    latest_run = (
        db.query(ExecutionRun)
        .filter(ExecutionRun.story_id == story.work_item_id)
        .order_by(ExecutionRun.id.desc())
        .first()
    )
    if stage == "QA_EXECUTION_QUEUED":
        if active_run:
            return {
                "stage_is_historical": False,
                "stage_label": f"{stage} (Active Run #{active_run.id}: {active_run.status})",
                "stage_recorded_at": synced_iso,
            }
        latest_note = f"latest Run #{latest_run.id} is {latest_run.status}" if latest_run else "no active queued run"
        return {
            "stage_is_historical": True,
            "stage_label": f"Historical trigger: {stage} ({latest_note})",
            "stage_recorded_at": synced_iso,
        }
    return {
        "stage_is_historical": True,
        "stage_label": f"Last workflow stage: {stage}",
        "stage_recorded_at": synced_iso,
    }


def _fetch_live_ado_metadata(work_item_ids: List[int]) -> Dict[str, Any]:
    """Read-only Azure DevOps batch fetch. Never modifies ADO or triggers lifecycles."""
    clean_ids = sorted({int(w) for w in work_item_ids if isinstance(w, int) and w > 0})
    fetched_at = datetime.now(timezone.utc).isoformat()
    if not clean_ids:
        return {"configured": bool(settings.AZURE_DEVOPS_PAT), "fetched_at": fetched_at, "items": {}, "error": None}
    try:
        from agent.azure_devops.client import AzureDevOpsClient
        client = AzureDevOpsClient()
    except Exception as exc:
        return {"configured": False, "fetched_at": fetched_at, "items": {}, "error": str(exc)}
    try:
        resp = client.request(
            "GET",
            "wit/workitems",
            params={"ids": ",".join(str(i) for i in clean_ids), "api-version": "7.1"},
            timeout=10,
            max_retries=1,
        )
        payload = resp.json() if hasattr(resp, "json") else {}
        items: Dict[int, Dict[str, Any]] = {}
        for wi in payload.get("value", []) or []:
            wid = wi.get("id")
            if not wid:
                continue
            fields = wi.get("fields") or {}
            col = (
                fields.get("System.BoardColumn")
                or fields.get("WEF_6D32A752002741549A1F268800BBE25E_Kanban.Column")
                or fields.get("System.State")
            )
            entry = {
                "work_item_id": int(wid),
                "title": str(fields.get("System.Title") or ""),
                "rev": wi.get("rev"),
                "state": str(fields.get("System.State") or ""),
                "board_column": str(col or ""),
                "changed_date": str(fields.get("System.ChangedDate") or ""),
                "area_path": str(fields.get("System.AreaPath") or ""),
                "iteration_path": str(fields.get("System.IterationPath") or ""),
                "tags": str(fields.get("System.Tags") or ""),
                "description": _ado_html_to_text(fields.get("System.Description")),
                "acceptance_criteria": _ado_html_to_text(fields.get("Microsoft.VSTS.Common.AcceptanceCriteria")),
                "fetched_at": fetched_at,
                "source": "live_azure_devops_readonly",
            }
            _LIVE_ADO_META_CACHE[int(wid)] = entry
            items[int(wid)] = entry
        return {"configured": True, "fetched_at": fetched_at, "items": {str(k): v for k, v in items.items()}, "error": None}
    except Exception as exc:
        logger.warning("Read-only live Azure DevOps metadata fetch failed: %s", exc)
        return {"configured": True, "fetched_at": fetched_at, "items": {}, "error": "Unable to reach Azure DevOps live API; displaying last-synchronized local metadata."}


def _run_brief(run: ExecutionRun) -> Dict[str, Any]:
    passed = run.passed_tests or 0
    failed = run.failed_tests or 0
    return {
        "id": run.id,
        "story_id": run.story_id,
        "execution_type": run.execution_type,
        "status": run.status,
        "passed_tests": passed,
        "failed_tests": failed,
        "skipped_tests": run.skipped_tests or 0,
        "blocked_tests": run.blocked_tests or 0,
        "total_tests": run.total_tests or 0,
        "duration_ms": run.duration_ms,
        "pass_rate": round(100 * passed / (passed + failed), 2) if (passed + failed) else None,
        "created_at": run.created_at.isoformat() if run.created_at else None,
    }


@dashboard_bp.route("/api/dashboard/stories", methods=["GET"])
def get_stories():
    """Return all tracked User Stories with summary metrics."""
    db = SessionLocal()
    try:
        stories = db.query(UserStory).order_by(UserStory.updated_at.desc()).all()
        scope_ids = set(load_application_context().get("regression_story_ids", []) or [])
        latest_reg = (
            db.query(ExecutionRun)
            .filter(ExecutionRun.execution_type == "REGRESSION", ExecutionRun.status.in_(["Passed", "Failed"]))
            .order_by(ExecutionRun.id.desc())
            .first()
        )
        reg_by_story = {}
        if latest_reg:
            for res in db.query(TestExecutionResult).filter_by(execution_run_id=latest_reg.id).all():
                if res.story_id is None:
                    continue
                bucket = reg_by_story.setdefault(res.story_id, {"passed": 0, "failed": 0, "skipped": 0, "blocked": 0, "total": 0})
                bucket["total"] += 1
                if res.status == "Passed":
                    bucket["passed"] += 1
                elif res.status in ("Failed", "Timed Out"):
                    bucket["failed"] += 1
                elif res.status == "Skipped":
                    bucket["skipped"] += 1
                elif res.status == "Blocked":
                    bucket["blocked"] += 1

        result = []
        for s in stories:
            test_cases_count = len(s.test_cases)
            scripts_count = len(s.scripts)
            validated_scripts_count = sum(1 for sc in s.scripts if sc.validation_status == "VALIDATED")
            blocked_cases_count = sum(
                1 for tc in s.test_cases if tc.feasibility_status in ["Automation Blocked", "Requires Test Data", "Requires Additional Information"]
            )
            approved_scripts_count = 0
            blocked_scripts_count = 0
            manual_review_scripts_count = 0
            rejected_scripts_count = 0
            for sc in s.scripts:
                version = db.get(ScriptVersion, sc.current_version_id) if sc.current_version_id else None
                issue = shared_demo_safety_issue(version.content if version else sc.script_content)
                if issue:
                    blocked_scripts_count += 1
                elif sc.approval_status == "APPROVED":
                    approved_scripts_count += 1
                elif sc.approval_status == "REJECTED":
                    rejected_scripts_count += 1
                else:
                    manual_review_scripts_count += 1

            latest_story_run = (
                db.query(ExecutionRun)
                .filter(ExecutionRun.story_id == s.work_item_id, ExecutionRun.execution_type.in_(["STORY", "MANUAL", "RERUN"]))
                .order_by(ExecutionRun.id.desc())
                .first()
            )
            open_defects = (
                db.query(BugMapping)
                .filter(BugMapping.story_id == s.work_item_id, BugMapping.status.in_(["PENDING_APPROVAL", "DEFERRED", "APPROVED_CREATING", "CREATE_SENT"]))
                .count()
            )
            published_defects = (
                db.query(BugMapping)
                .filter(BugMapping.story_id == s.work_item_id, BugMapping.ado_bug_id.isnot(None))
                .count()
            )
            reg_slice = reg_by_story.get(s.work_item_id) if (latest_reg and s.work_item_id in scope_ids) else None
            meta = _extract_story_metadata_from_webhooks(db, s.work_item_id)
            stage_info = _story_stage_info(db, s)
            live_entry = _LIVE_ADO_META_CACHE.get(s.work_item_id)

            result.append(
                {
                    "work_item_id": s.work_item_id,
                    "title": s.title,
                    "state": s.state,
                    "board_column": s.board_column,
                    "current_stage": s.current_stage,
                    "stage_is_historical": stage_info["stage_is_historical"],
                    "stage_label": stage_info["stage_label"],
                    "stage_recorded_at": stage_info["stage_recorded_at"],
                    "last_processed_rev": s.last_processed_rev,
                    "last_synced_at": s.updated_at.isoformat() if s.updated_at else None,
                    "latest_webhook_rev": meta["latest_webhook_rev"],
                    "latest_webhook_column": meta["latest_webhook_column"],
                    "latest_webhook_state": meta["latest_webhook_state"],
                    "latest_webhook_at": meta["latest_webhook_at"],
                    "live_ado": live_entry,
                    "test_cases_count": test_cases_count,
                    "scripts_count": scripts_count,
                    "validated_scripts_count": validated_scripts_count,
                    "blocked_cases_count": blocked_cases_count,
                    "approved_scripts_count": approved_scripts_count,
                    "manual_review_scripts_count": manual_review_scripts_count,
                    "rejected_scripts_count": rejected_scripts_count,
                    "blocked_scripts_count": blocked_scripts_count,
                    "in_regression_scope": s.work_item_id in scope_ids,
                    "latest_story_run": _run_brief(latest_story_run) if latest_story_run else None,
                    "latest_regression_run": ({**_run_brief(latest_reg), "story_counts": reg_slice} if (latest_reg and reg_slice) else None),
                    "open_defects_count": open_defects,
                    "published_defects_count": published_defects,
                    "updated_at": s.updated_at.isoformat() if s.updated_at else None,
                    "ado_url": f"https://dev.azure.com/{settings.AZURE_DEVOPS_ORG}/{settings.AZURE_DEVOPS_PROJECT}/_workitems/edit/{s.work_item_id}",
                }
            )
        return jsonify(result)
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/stories/live-metadata", methods=["GET"])
def get_live_story_metadata():
    """Fetch read-only live Azure DevOps metadata without modifying ADO or DB lifecycle state."""
    db = SessionLocal()
    try:
        raw_ids = request.args.get("ids", "").strip()
        if raw_ids:
            try:
                ids = [int(part.strip()) for part in raw_ids.split(",") if part.strip()]
            except ValueError:
                return jsonify({"error": "ids must be comma-separated integers."}), 400
        else:
            ids = [row[0] for row in db.query(UserStory.work_item_id).all()]
    finally:
        db.close()

    refresh = request.args.get("refresh", "0").lower() in ("1", "true", "yes")
    if not refresh and all(i in _LIVE_ADO_META_CACHE for i in ids) and ids:
        cached = {str(i): _LIVE_ADO_META_CACHE[i] for i in ids if i in _LIVE_ADO_META_CACHE}
        latest_fetch = max((v.get("fetched_at") or "" for v in cached.values()), default=None)
        return jsonify({"configured": bool(settings.AZURE_DEVOPS_PAT), "fetched_at": latest_fetch, "items": cached, "error": None, "cached": True})

    res = _fetch_live_ado_metadata(ids)
    res["cached"] = False
    return jsonify(res)


@dashboard_bp.route("/api/dashboard/stories/<int:story_id>/details", methods=["GET"])
def get_story_details(story_id: int):
    """Return full details of a story, its test cases, generated scripts, and audit trail."""
    db = SessionLocal()
    try:
        story = db.query(UserStory).filter(UserStory.work_item_id == story_id).first()
        if not story:
            return jsonify({"error": f"Story #{story_id} not found."}), 404

        meta = _extract_story_metadata_from_webhooks(db, story_id)
        script_by_case = {sc.test_case_id: sc for sc in story.scripts}

        latest_story_run = (
            db.query(ExecutionRun)
            .filter(ExecutionRun.story_id == story_id, ExecutionRun.execution_type.in_(["STORY", "MANUAL", "RERUN"]))
            .order_by(ExecutionRun.id.desc())
            .first()
        )
        latest_reg_run = (
            db.query(ExecutionRun)
            .filter(ExecutionRun.execution_type == "REGRESSION", ExecutionRun.status.in_(["Passed", "Failed"]))
            .order_by(ExecutionRun.id.desc())
            .first()
        )
        story_results_by_case = {}
        if latest_story_run:
            for r in db.query(TestExecutionResult).filter_by(execution_run_id=latest_story_run.id).all():
                if r.test_case_id is not None:
                    story_results_by_case[r.test_case_id] = {
                        "run_id": latest_story_run.id, "result_id": r.id, "status": r.status,
                        "duration_ms": r.duration_ms, "script_version_id": r.script_version_id,
                    }
        reg_results_by_case = {}
        if latest_reg_run:
            for r in db.query(TestExecutionResult).filter_by(execution_run_id=latest_reg_run.id, story_id=story_id).all():
                if r.test_case_id is not None:
                    reg_results_by_case[r.test_case_id] = {
                        "run_id": latest_reg_run.id, "result_id": r.id, "status": r.status,
                        "duration_ms": r.duration_ms, "script_version_id": r.script_version_id,
                    }

        test_cases_data = []
        for tc in story.test_cases:
            try:
                steps = json.loads(tc.steps_json)
            except Exception:
                steps = []
            try:
                preconditions = json.loads(tc.preconditions_json) if tc.preconditions_json else []
            except Exception:
                preconditions = []
            try:
                test_data = json.loads(tc.test_data_json) if tc.test_data_json else []
            except Exception:
                test_data = []
            try:
                assumptions = json.loads(tc.assumptions_json) if tc.assumptions_json else []
            except Exception:
                assumptions = []

            sc = script_by_case.get(tc.id)
            version = db.get(ScriptVersion, sc.current_version_id) if (sc and sc.current_version_id) else None
            issue = shared_demo_safety_issue(version.content if version else sc.script_content) if sc else None
            auth_status = ("BLOCKED" if issue else sc.approval_status) if sc else None
            auth_source = authorization_source_for_version(db, sc, version) if (sc and version and not issue) else None
            executable = bool(sc and version and sc.validation_status == "VALIDATED" and auth_status == "APPROVED" and not issue)
            inelig_reason = None
            if not sc:
                inelig_reason = "No automation script generated for this test case."
            elif issue:
                inelig_reason = issue
            elif sc.validation_status != "VALIDATED":
                inelig_reason = f"Script validation status is {sc.validation_status}."
            elif auth_status != "APPROVED":
                inelig_reason = f"Script approval status is {auth_status}; explicit authorization is required."

            test_cases_data.append(
                {
                    "id": tc.id,
                    "ado_test_case_id": tc.ado_test_case_id,
                    "title": tc.title,
                    "description": tc.description or "",
                    "priority": tc.priority,
                    "source": tc.source,
                    "feasibility_status": tc.feasibility_status,
                    "block_reason": tc.block_reason,
                    "preconditions": preconditions,
                    "test_data": test_data,
                    "assumptions": assumptions,
                    "steps": steps,
                    "script_id": sc.id if sc else None,
                    "version_id": version.id if version else None,
                    "version_number": version.version_number if version else None,
                    "content_hash": version.content_hash if version else None,
                    "validation_status": sc.validation_status if sc else None,
                    "approval_status": auth_status,
                    "authorization_source": auth_source,
                    "is_blocked": bool(issue),
                    "executable": executable,
                    "ineligibility_reason": inelig_reason,
                    "latest_story_result": story_results_by_case.get(tc.id),
                    "latest_regression_result": reg_results_by_case.get(tc.id),
                }
            )

        scripts_data = []
        for sc in story.scripts:
            version = db.get(ScriptVersion, sc.current_version_id) if sc.current_version_id else None
            issue = shared_demo_safety_issue(version.content if version else sc.script_content)
            auth_source = authorization_source_for_version(db, sc, version) if (version and not issue) else None
            scripts_data.append(
                {
                    "id": sc.id,
                    "test_case_id": sc.test_case_id,
                    "file_path": sc.file_path,
                    "validation_status": sc.validation_status,
                    "validation_errors": sc.validation_errors,
                    "approval_status": "BLOCKED" if issue else sc.approval_status,
                    "authorization_source": auth_source,
                    "is_blocked": bool(issue),
                    "block_reason": issue,
                    "version_id": version.id if version else None,
                    "version_number": version.version_number if version else None,
                    "content_hash": version.content_hash if version else None,
                    "script_content": sc.script_content,
                    "created_at": sc.created_at.isoformat() if sc.created_at else None,
                }
            )

        audit_logs = (
            db.query(AuditLog)
            .filter(AuditLog.work_item_id == story_id)
            .order_by(AuditLog.timestamp.desc())
            .all()
        )
        logs_data = [
            {
                "id": l.id,
                "stage": l.stage,
                "status": l.status,
                "message": l.message,
                "timestamp": l.timestamp.isoformat() if l.timestamp else None,
            }
            for l in audit_logs
        ]
        story_runs = (
            db.query(ExecutionRun)
            .filter(ExecutionRun.story_id == story_id)
            .order_by(ExecutionRun.id.desc())
            .limit(30)
            .all()
        )
        story_defects = (
            db.query(BugMapping)
            .filter(BugMapping.story_id == story_id)
            .order_by(BugMapping.id.desc())
            .all()
        )

        stage_info = _story_stage_info(db, story)
        live_entry = _LIVE_ADO_META_CACHE.get(story_id)
        return jsonify(
            {
                "story": {
                    "work_item_id": story.work_item_id,
                    "title": story.title,
                    "state": story.state,
                    "board_column": story.board_column,
                    "current_stage": story.current_stage,
                    "stage_is_historical": stage_info["stage_is_historical"],
                    "stage_label": stage_info["stage_label"],
                    "stage_recorded_at": stage_info["stage_recorded_at"],
                    "last_processed_rev": story.last_processed_rev,
                    "last_synced_at": story.updated_at.isoformat() if story.updated_at else None,
                    "latest_webhook_rev": meta["latest_webhook_rev"],
                    "latest_webhook_column": meta["latest_webhook_column"],
                    "latest_webhook_state": meta["latest_webhook_state"],
                    "latest_webhook_at": meta["latest_webhook_at"],
                    "live_ado": live_entry,
                    "description": (live_entry.get("description") if live_entry and live_entry.get("description") else meta["description"]),
                    "acceptance_criteria": (live_entry.get("acceptance_criteria") if live_entry and live_entry.get("acceptance_criteria") else meta["acceptance_criteria"]),
                    "area_path": (live_entry.get("area_path") if live_entry and live_entry.get("area_path") else meta["area_path"]),
                    "iteration_path": (live_entry.get("iteration_path") if live_entry and live_entry.get("iteration_path") else meta["iteration_path"]),
                    "tags": (live_entry.get("tags") if live_entry and live_entry.get("tags") else meta["tags"]),
                    "ado_url": f"https://dev.azure.com/{settings.AZURE_DEVOPS_ORG}/{settings.AZURE_DEVOPS_PROJECT}/_workitems/edit/{story.work_item_id}",
                },
                "test_cases": test_cases_data,
                "generated_scripts": scripts_data,
                "audit_logs": logs_data,
                "executions": [_run_brief(r) for r in story_runs],
                "latest_story_run": _run_brief(latest_story_run) if latest_story_run else None,
                "latest_regression_run": _run_brief(latest_reg_run) if latest_reg_run else None,
                "defects": [
                    {
                        "id": d.id,
                        "title": d.title,
                        "status": d.status,
                        "bug_id": d.ado_bug_id,
                        "ado_bug_url": d.ado_bug_url,
                        "test_case_id": d.test_case_id,
                        "execution_run_id": d.execution_run_id,
                        "severity": d.severity,
                        "priority": d.priority,
                    }
                    for d in story_defects
                ],
            }
        )
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/stories/<int:story_id>/execute", methods=["POST"])
def execute_story_workspace(story_id: int):
    """Queue an authorized story-scoped or selected-case execution using the single worker."""
    db = SessionLocal()
    try:
        story = db.query(UserStory).filter(UserStory.work_item_id == story_id).first()
        if not story:
            return jsonify({"error": f"Story #{story_id} not found."}), 404

        data = request.get_json(silent=True) or {}
        actor = str(data.get("operator_id", ""))
        token = request.headers.get("X-Script-Approver-Token", "")
        if (
            not settings.SCRIPT_APPROVER_ID
            or not settings.SCRIPT_APPROVER_TOKEN
            or not hmac.compare_digest(actor, settings.SCRIPT_APPROVER_ID)
            or not hmac.compare_digest(token, settings.SCRIPT_APPROVER_TOKEN)
        ):
            return jsonify({"error": "Authorized script operator credentials are required."}), 403
        if data.get("confirm") is not True:
            return jsonify({"error": "Explicit confirmation is required."}), 400

        target_error = validate_execution_target(
            settings.TEST_BASE_URL, settings.TEST_ENVIRONMENT, settings.TRUSTED_TEST_BASE_URLS
        )
        if target_error:
            return jsonify({"error": target_error}), 409

        active = (
            db.query(ExecutionRun)
            .filter(ExecutionRun.story_id == story_id, ExecutionRun.status.in_(["Queued", "Running"]))
            .first()
        )
        if active:
            return jsonify({"error": f"Execution Run #{active.id} is already {active.status} for Story #{story_id}."}), 409

        requested_case_ids = data.get("test_case_ids")
        if requested_case_ids is not None:
            if (
                not isinstance(requested_case_ids, list)
                or not requested_case_ids
                or any(type(cid) is not int for cid in requested_case_ids)
            ):
                return jsonify({"error": "test_case_ids must be a non-empty list of integers."}), 400
            requested_set = set(requested_case_ids)
        else:
            requested_set = None

        root = settings.get_playwright_dir().resolve()
        all_story_scripts = db.query(GeneratedScript).filter(GeneratedScript.story_id == story_id).all()
        eligible_scripts = []
        excluded = []
        for sc in all_story_scripts:
            if requested_set is not None and sc.test_case_id not in requested_set:
                continue
            issue = shared_demo_safety_issue(sc.script_content)
            if issue:
                excluded.append({"script_id": sc.id, "test_case_id": sc.test_case_id, "reason": issue})
                continue
            path = settings.resolve_relocated_path(sc.file_path, root=root)
            if not path or root not in path.parents or not path.is_file():
                excluded.append({"script_id": sc.id, "test_case_id": sc.test_case_id, "reason": "Script file missing or outside framework."})
                continue
            try:
                disk_text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                excluded.append({"script_id": sc.id, "test_case_id": sc.test_case_id, "reason": "Unable to read script source."})
                continue
            version = authorized_version(db, sc, disk_text)
            if not version:
                excluded.append({"script_id": sc.id, "test_case_id": sc.test_case_id, "reason": f"Not approved/validated for current bytes ({sc.approval_status})."})
                continue
            eligible_scripts.append(sc)

        if requested_set is not None and excluded:
            return jsonify({
                "error": "One or more selected test cases are not eligible for execution.",
                "excluded": excluded,
            }), 409
        if requested_set is not None and len({s.test_case_id for s in eligible_scripts}) != len(requested_set):
            return jsonify({"error": "One or more selected test cases do not belong to this story or lack automation scripts."}), 409
        if not eligible_scripts:
            return jsonify({"error": "No approved, validated automation scripts are eligible for this story."}), 409

        selected_script_ids = [s.id for s in eligible_scripts]
        exec_type = "MANUAL" if requested_set is not None else "STORY"
        db.add(
            AuditLog(
                work_item_id=story_id,
                stage="STORY_WORKSPACE_EXECUTE",
                status="QUEUED",
                message=f"Operator {actor} queued {exec_type} execution for Story #{story_id} ({len(selected_script_ids)} scripts).",
            )
        )
        db.commit()
        run_id = PlaywrightExecutionService().queue(story_id, exec_type, selected_script_ids)
        return jsonify({
            "status": "QUEUED",
            "execution_run_id": run_id,
            "story_id": story_id,
            "execution_type": exec_type,
            "selected_script_ids": selected_script_ids,
            "selected_case_ids": [s.test_case_id for s in eligible_scripts],
            "excluded_count": len(excluded),
        }), 202
    finally:
        db.close()


@dashboard_bp.route('/api/dashboard/test-cases',methods=['GET'])
def list_test_cases():
    db=SessionLocal()
    try:
        rows=db.query(TestCase).order_by(TestCase.story_id,TestCase.id).all()
        stories={s.work_item_id: s.title for s in db.query(UserStory).all()}
        scripts_by_case={sc.test_case_id: sc for sc in db.query(GeneratedScript).all()}
        items=[]
        for row in rows:
            sc=scripts_by_case.get(row.id)
            version=db.get(ScriptVersion,sc.current_version_id) if (sc and sc.current_version_id) else None
            issue=shared_demo_safety_issue(version.content if version else sc.script_content) if sc else None
            auth_source=authorization_source_for_version(db,sc,version) if (sc and version and not issue) else None
            latest_res=(
                db.query(TestExecutionResult)
                .filter(TestExecutionResult.test_case_id==row.id)
                .order_by(TestExecutionResult.id.desc())
                .first()
            )
            def _load_list(raw):
                try: return json.loads(raw) if raw else []
                except (TypeError,ValueError): return []
            items.append({
                'id':row.id,
                'ado_test_case_id':row.ado_test_case_id,
                'story_id':row.story_id,
                'story_title':stories.get(row.story_id),
                'title':row.title,
                'description':row.description,
                'priority':row.priority,
                'source':row.source,
                'feasibility_status':row.feasibility_status,
                'block_reason':row.block_reason,
                'preconditions':_load_list(row.preconditions_json),
                'test_data':_load_list(row.test_data_json),
                'steps':_load_list(row.steps_json),
                'script_id':sc.id if sc else None,
                'version_id':version.id if version else None,
                'version_number':version.version_number if version else None,
                'validation_status':sc.validation_status if sc else None,
                'approval_status':('BLOCKED' if issue else sc.approval_status) if sc else None,
                'authorization_source':auth_source,
                'is_blocked':bool(issue),
                'latest_result':({
                    'run_id':latest_res.execution_run_id,
                    'status':latest_res.status,
                    'duration_ms':latest_res.duration_ms,
                    'script_version_id':latest_res.script_version_id,
                    'created_at':latest_res.created_at.isoformat() if latest_res.created_at else None,
                } if latest_res else None),
            })
        return jsonify(items)
    finally:db.close()


@dashboard_bp.route('/api/dashboard/failures', methods=['GET'])
def list_failures():
    """Return recorded failed execution results joined with failure analysis and proposals."""
    db=SessionLocal()
    try:
        failed_results=(
            db.query(TestExecutionResult)
            .filter(TestExecutionResult.status.in_(['Failed','Timed Out']))
            .order_by(TestExecutionResult.id.desc())
            .limit(200)
            .all()
        )
        items=[]
        for r in failed_results:
            analysis=db.query(FailureAnalysis).filter_by(result_id=r.id).first()
            proposal=db.query(BugMapping).filter_by(result_id=r.id).first()
            run=db.get(ExecutionRun,r.execution_run_id)
            case=db.get(TestCase,r.test_case_id) if r.test_case_id else None
            story=db.get(UserStory,r.story_id) if r.story_id else None
            version=db.get(ScriptVersion,r.script_version_id) if r.script_version_id else None
            items.append({
                'result_id':r.id,
                'execution_run_id':r.execution_run_id,
                'execution_type':run.execution_type if run else None,
                'story_id':r.story_id,
                'story_title':story.title if story else None,
                'test_case_id':r.test_case_id,
                'ado_test_case_id':r.ado_test_case_id or (case.ado_test_case_id if case else None),
                'test_title':r.test_title or (case.title if case else None),
                'status':r.status,
                'expected_result':r.expected_result,
                'actual_result':r.actual_result or r.error_message,
                'script_version_id':r.script_version_id,
                'script_version_number':version.version_number if version else None,
                'duration_ms':r.duration_ms,
                'created_at':r.created_at.isoformat() if r.created_at else None,
                'failure_analysis':({
                    'id':analysis.id,
                    'category':analysis.category,
                    'summary':strip_ansi(analysis.summary),
                    'probable_root_cause':analysis.probable_root_cause,
                    'severity':analysis.severity,
                    'priority':analysis.priority,
                    'recommended_action':analysis.recommended_action,
                    'bug_recommended':bool(analysis.bug_recommended),
                } if analysis else None),
                'proposal':({
                    'id':proposal.id,
                    'status':proposal.status,
                    'ado_bug_id':proposal.ado_bug_id,
                    'ado_bug_url':proposal.ado_bug_url,
                } if proposal else None),
            })
        return jsonify(items)
    finally:db.close()


@dashboard_bp.route("/api/dashboard/trigger", methods=["POST"])
def manual_trigger():
    """Manual trigger endpoint allowing UI users to initiate Code Review or QA Done."""
    data = request.get_json(silent=True) or {}
    work_item_id = data.get("work_item_id")
    action = data.get("action", "CODE_REVIEW")

    if not work_item_id:
        return jsonify({"error": "work_item_id is required."}), 400

    orch = WorkflowOrchestrator()
    if action == "CODE_REVIEW":
        result = orch.handle_code_review(int(work_item_id))
    elif action == "QA_DONE":
        result = orch.handle_qa_done(int(work_item_id))
    elif action == "QA":
        result = orch.handle_qa(int(work_item_id))
    else:
        return jsonify({"error": f"Invalid action '{action}'"}), 400

    return jsonify(result), (200 if result.get("status") in ["SUCCESS", "SKIPPED_DUPLICATE", "QUEUED", "MANUAL_REVIEW_REQUIRED"] else 500)


@dashboard_bp.route("/api/dashboard/executions", methods=["GET"])
def execution_history():
    db=SessionLocal()
    try:
        q=db.query(ExecutionRun)
        for field in ("story_id", "execution_type", "status"):
            value=request.args.get(field)
            if value: q=q.filter(getattr(ExecutionRun, field)==value)
        runs=q.order_by(ExecutionRun.created_at.desc()).limit(200).all()
        return jsonify([{"id":r.id,"run_key":r.run_key,"story_id":r.story_id,"execution_type":r.execution_type,"status":r.status,"total_tests":r.total_tests,"passed_tests":r.passed_tests,"failed_tests":r.failed_tests,"skipped_tests":r.skipped_tests,"blocked_tests":r.blocked_tests,"duration_ms":r.duration_ms,"created_at":r.created_at.isoformat() if r.created_at else None} for r in runs])
    finally: db.close()

@dashboard_bp.route("/api/dashboard/executions/<int:run_id>", methods=["GET"])
def execution_details(run_id):
    db=SessionLocal()
    try:
        run=db.get(ExecutionRun,run_id)
        if not run: return jsonify({"error":"Execution run not found"}),404
        results=db.query(TestExecutionResult).filter_by(execution_run_id=run_id).order_by(TestExecutionResult.id.asc()).all()
        def artifact_link(path):
            directory=_safe_run_artifact_directory(run)
            if not directory or not path:return None
            candidate=settings.resolve_relocated_path(path,root=directory,marker_dir=directory.name)
            if not candidate or directory not in candidate.parents or not candidate.is_file():return None
            return url_for('dashboard.execution_artifact',run_id=run.id,artifact=candidate.relative_to(directory).as_posix())
        directory=_safe_run_artifact_directory(run)
        report=artifact_link(str(directory/'results.json')) if directory else None
        html_report=artifact_link(str(directory/'html-report'/'index.html')) if directory else None
        last_run_log=None
        if directory:
            last_run_file=(directory/'test-output'/'.last-run.json').resolve()
            if directory in last_run_file.parents and last_run_file.is_file():
                try:last_run_log=json.loads(last_run_file.read_text(encoding='utf-8'))
                except (OSError,ValueError,TypeError):last_run_log=None
        saved=db.query(ExecutionExplanation).filter_by(execution_run_id=run.id).first()
        if saved:
            try:summary=json.loads(saved.facts_json)
            except (ValueError,TypeError):summary={'available':False,'reason':'Persisted summary is unreadable.'}
            summary['explanation']=saved.explanation;summary['recommendation']=saved.recommendation;summary['explanation_source']=saved.source
        else:summary=summarize_execution(db,run)
        story=db.get(UserStory,run.story_id) if run.story_id else None
        passed_cnt=run.passed_tests or 0; failed_cnt=run.failed_tests or 0
        pass_rate=summary.get('pass_rate') if isinstance(summary,dict) else None
        if pass_rate is None and (passed_cnt+failed_cnt):
            pass_rate=round(100*passed_cnt/(passed_cnt+failed_cnt),2)
        run_notifs=db.query(Notification).filter_by(execution_run_id=run.id).order_by(Notification.created_at.asc(),Notification.id.asc()).all()
        logs=[{"timestamp":n.created_at.isoformat() if n.created_at else None,"event":n.event_type,"severity":n.severity,"title":n.title,"message":n.message} for n in run_notifs]
        proposals=[{"id":b.id,"title":b.title,"status":b.status,"severity":b.severity,"priority":b.priority,"bug_id":b.ado_bug_id,"result_id":b.result_id} for b in db.query(BugMapping).filter_by(execution_run_id=run.id).order_by(BugMapping.id.asc()).all()]
        enriched_results=[]
        for x in results:
            version=db.get(ScriptVersion,x.script_version_id) if x.script_version_id else None
            case=db.get(TestCase,x.test_case_id) if x.test_case_id else None
            analysis=db.query(FailureAnalysis).filter_by(result_id=x.id).first()
            expected_summary=x.expected_result
            if not expected_summary and case:
                expected_summary=case.description
                if case.steps_json:
                    try:
                        steps=json.loads(case.steps_json)
                        if isinstance(steps,list) and steps and isinstance(steps[-1],dict) and steps[-1].get("expected_result"):
                            expected_summary=steps[-1]["expected_result"]
                    except (ValueError,TypeError):pass
            actual_summary=x.actual_result or x.error_message or (f"{x.status} in {x.duration_ms} ms" if x.duration_ms is not None else x.status)
            enriched_results.append({
                "id":x.id,"title":x.test_title,"test_case_id":x.test_case_id,
                "ado_test_case_id":x.ado_test_case_id or (case.ado_test_case_id if case else None),
                "status":x.status,"expected_result":x.expected_result,"expected_summary":expected_summary,
                "actual_result":x.actual_result,"actual_summary":actual_summary,
                "error_message":x.error_message,"stack_trace":x.stack_trace,
                "screenshot_path":x.screenshot_path,"trace_path":x.trace_path,
                "screenshot_url":artifact_link(x.screenshot_path),"trace_url":artifact_link(x.trace_path),
                "duration_ms":x.duration_ms,"script_version_id":x.script_version_id,
                "script_id":version.script_id if version else None,
                "script_version_number":version.version_number if version else None,
                "script_version_hash":version.content_hash if version else None,
                "failure_analysis":({"category":analysis.category,"summary":analysis.summary,"probable_root_cause":analysis.probable_root_cause,"recommended_action":analysis.recommended_action,"severity":analysis.severity,"priority":analysis.priority,"bug_recommended":bool(analysis.bug_recommended)} if analysis else None),
            })
        return jsonify({
            "run":{
                "id":run.id,"story_id":run.story_id,"story_title":story.title if story else None,
                "status":run.status,"execution_type":run.execution_type,"browser":run.browser,"environment":run.environment,
                "total_tests":run.total_tests or 0,"passed_tests":passed_cnt,"failed_tests":failed_cnt,
                "skipped_tests":run.skipped_tests or 0,"blocked_tests":run.blocked_tests or 0,
                "duration_ms":run.duration_ms,"pass_rate":pass_rate,
                "started_at":run.started_at.isoformat() if run.started_at else None,
                "ended_at":run.ended_at.isoformat() if run.ended_at else None,
                "created_at":run.created_at.isoformat() if run.created_at else None,
                "report_path":run.report_path,"report_url":report,"html_report_url":html_report,
                "error_message":run.error_message,"last_run_log":last_run_log,"logs":logs,
            },
            "summary":summary,
            "defect_proposals":proposals,
            "results":enriched_results,
        })
    finally: db.close()


def _safe_run_artifact_directory(run):
    if not run.report_path:return None
    pw_root=settings.get_playwright_dir().resolve()
    root=(pw_root/'execution-artifacts').resolve()
    directory=settings.resolve_relocated_path(run.report_path,root=pw_root)
    return directory if directory and root in directory.parents and directory.is_dir() else None


@dashboard_bp.route('/api/dashboard/executions/<int:run_id>/artifacts/<path:artifact>', methods=['GET'])
def execution_artifact(run_id,artifact):
    db=SessionLocal()
    try:
        run=db.get(ExecutionRun,run_id)
        directory=_safe_run_artifact_directory(run) if run else None
        if not directory:abort(404)
        candidate=(directory/artifact).resolve()
        if directory not in candidate.parents or not candidate.is_file():abort(404)
        # Reports originate from test output; download rather than execute HTML
        # within the dashboard's privileged origin.
        return send_file(candidate,as_attachment=True,download_name=candidate.name)
    finally:db.close()

@dashboard_bp.route("/api/dashboard/executions/<int:run_id>/cancel", methods=["POST"])
def cancel_execution(run_id):
    data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
    token=request.headers.get('X-Script-Approver-Token','')
    if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
            or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
            or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
        return jsonify({'error':'Authorized script operator credentials are required.'}),403
    if data.get('confirm') is not True:
        return jsonify({'error':'Explicit confirmation is required.'}),400
    return jsonify({"cancelled":PlaywrightExecutionService().cancel(run_id)})


@dashboard_bp.route('/api/dashboard/executions/<int:run_id>/rerun',methods=['POST'])
def rerun_execution(run_id):
    """Queue only an explicitly requested scope; the worker rechecks authorization."""
    db=SessionLocal()
    try:
        data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
        token=request.headers.get('X-Script-Approver-Token','')
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({'error':'Authorized script operator credentials are required.'}),403
        if data.get('confirm') is not True:return jsonify({'error':'Explicit confirmation is required.'}),400
        run=db.get(ExecutionRun,run_id)
        if not run:return jsonify({'error':'Execution run not found.'}),404
        if run.status in ('Queued','Running'):return jsonify({'error':'Wait for the original run to finish before rerunning.'}),409
        mode=data.get('mode'); rows=db.query(TestExecutionResult).filter_by(execution_run_id=run_id).all()
        if mode not in ('all','failed','selected','module'):return jsonify({'error':'Unknown rerun scope.'}),400
        if mode=='selected':
            selected=data.get('result_ids')
            if not isinstance(selected,list) or not selected or any(type(value) is not int for value in selected):
                return jsonify({'error':'Select recorded result IDs.'}),400
            if not set(selected).issubset({row.id for row in rows}):return jsonify({'error':'Selected results must belong to this run.'}),400
            rows=[row for row in rows if row.id in selected]
        elif mode=='failed':rows=[row for row in rows if row.status in ('Failed','Timed Out')]
        story_id=run.story_id;execution_type='REGRESSION' if run.execution_type=='REGRESSION' else 'RERUN'
        if mode=='module':
            module=data.get('story_id')
            if type(module) is not int:return jsonify({'error':'A module story ID is required.'}),400
            scope=load_application_context().get('regression_story_ids',[])
            if run.execution_type=='REGRESSION':
                if not isinstance(scope,list) or module not in scope:return jsonify({'error':'Module is outside the configured regression scope.'}),400
            elif module!=run.story_id:return jsonify({'error':'Module is outside this story run.'}),400
            story_id=module;execution_type='RERUN'
        script_ids=None
        if mode in ('failed','selected'):
            if any(row.script_version_id is None for row in rows):
                return jsonify({'error':'Historical results without version linkage cannot be safely mapped to scripts for rerun.'}),409
            case_ids={row.test_case_id for row in rows if row.test_case_id is not None}
            if not case_ids:return jsonify({'error':'No mapped test cases are available for this rerun.'}),409
            scripts=db.query(GeneratedScript).filter(GeneratedScript.test_case_id.in_(case_ids)).all()
            script_ids=[script.id for script in scripts]
            if not script_ids:return jsonify({'error':'No current scripts map to the selected results.'}),409
        new_id=PlaywrightExecutionService().queue(story_id,execution_type,script_ids)
        return jsonify({'status':'QUEUED','execution_run_id':new_id,'scope':mode}),202
    finally:db.close()


@dashboard_bp.route('/api/dashboard/executions/<int:run_id>/compare/<int:other_id>',methods=['GET'])
def compare_executions(run_id,other_id):
    db=SessionLocal()
    try:
        first=db.get(ExecutionRun,run_id);second=db.get(ExecutionRun,other_id)
        if not first or not second:return jsonify({'error':'Execution run not found.'}),404
        def statuses(identifier):
            result={}
            for row in db.query(TestExecutionResult).filter_by(execution_run_id=identifier).all():
                if row.test_case_id is None or row.script_version_id is None:continue
                key=(row.test_case_id,row.script_version_id)
                prior=result.get(key)
                if prior is None or row.status in ('Failed','Timed Out'):result[key]=row.status
            return result
        before,after=statuses(run_id),statuses(other_id);newly_failed=[];fixed=[];persistent=[]
        for case_id,version_id in sorted(set(before)&set(after)):
            old,new=before[(case_id,version_id)],after[(case_id,version_id)];old_failed=old in ('Failed','Timed Out');new_failed=new in ('Failed','Timed Out')
            case=db.get(TestCase,case_id);item={'test_case_id':case_id,'script_version_id':version_id,'ado_test_case_id':case.ado_test_case_id if case else None,'title':case.title if case else None}
            if old=='Passed' and new_failed:newly_failed.append(item)
            elif old_failed and new=='Passed':fixed.append(item)
            elif old_failed and new_failed:persistent.append(item)
        return jsonify({'baseline_run_id':run_id,'comparison_run_id':other_id,'newly_failed':newly_failed,'fixed':fixed,
                        'persistent_failures':persistent,'note':'Only recorded results for the same case and exact script version are classified; changed versions, skipped or absent cases are not inferred.'})
    finally:db.close()

def _extract_assertions(source: str) -> List[str]:
    """Extract readable Playwright expect(...) assertion snippets for human review."""
    if not source:
        return []
    found = []
    for line in source.splitlines():
        stripped = line.strip()
        if "expect(" in stripped:
            for part in stripped.split(";"):
                part = part.strip()
                if "expect(" in part:
                    found.append(part[:220])
                    if len(found) >= 8:
                        return found
    return found


@dashboard_bp.route("/api/dashboard/script-reviews", methods=["GET"])
def script_reviews():
    """Expose current sources and recorded evidence for individual human review."""
    db=SessionLocal()
    try:
        scope_ids = set(load_application_context().get("regression_story_ids", []) or [])
        items=[]
        for script in db.query(GeneratedScript).order_by(GeneratedScript.story_id, GeneratedScript.id).all():
            case=db.get(TestCase,script.test_case_id); story=db.get(UserStory,script.story_id)
            in_scope = bool(script.story_id in scope_ids) if scope_ids else bool(story is not None)
            version=db.get(ScriptVersion,script.current_version_id) if script.current_version_id else None
            if version and version.script_id != script.id:version=None
            latest=(db.query(ScriptVersionValidation).filter_by(version_id=version.id).order_by(ScriptVersionValidation.id.desc()).first() if version else None)
            approval=(db.query(ScriptVersionApproval).filter_by(version_id=version.id).order_by(ScriptVersionApproval.id.desc()).first() if version else None)
            live_result=(db.query(TestExecutionResult).filter_by(script_version_id=version.id).order_by(TestExecutionResult.id.desc()).first() if version else None)
            def parse(value):
                try:return json.loads(value) if value else []
                except (TypeError,ValueError):return []
            version_status=latest.status if latest else (version.validation_status if version else 'PENDING')
            issue=shared_demo_safety_issue(version.content) if version else None
            recorded_approval=bool(approval and approval.decision=='APPROVED' and script.approval_status=='APPROVED')
            authorized=False
            if recorded_approval and not issue:
                try:
                    root=settings.get_playwright_dir().resolve();path=settings.resolve_relocated_path(script.file_path,root=root)
                    authorized=bool(path and root in path.parents and path.is_file() and authorized_version(db,script,path.read_text(encoding='utf-8')))
                except (OSError,UnicodeError):pass
                if not authorized:issue='Current source or validation no longer matches the recorded approval.'
            auth_source = authorization_source_for_version(db, script, version) if authorized else None
            quality_eval = evaluate_script_version_quality(db, script, use_llm=False, persist=False)
            policy_decision = {'eligible': quality_eval['eligible'], 'reasons': quality_eval['human_intervention_reasons']}
            items.append({'id':script.id,'story_id':script.story_id,'story_title':story.title if story else None,
                'in_execution_scope': in_scope,
                'scope_status': 'IN_SCOPE' if in_scope else 'OUT_OF_SCOPE_HISTORICAL',
                'test_case_id':case.ado_test_case_id if case else None,'case_title':case.title if case else None,
                'objective':case.description if case else None,'ac_source':case.source if case else None,
                'preconditions':parse(case.preconditions_json) if case else [],
                'fixture_note':('Uses a uniquely created demo customer instead of the shared example account; original case data is unchanged.' if version and any(marker in version.content for marker in ('qa-login-','qa-reset-','qa-cart-')) else None),
                'test_data':parse(case.test_data_json) if case else [],'steps':parse(case.steps_json) if case else [],
                'assertions':_extract_assertions(version.content if version else ''),
                'live_execution':({'run_id':live_result.execution_run_id,'status':live_result.status,'created_at':live_result.created_at.isoformat() if live_result.created_at else None} if live_result else None),
                'policy_eligibility':{'eligible':bool(policy_decision['eligible'] and not issue),'reasons':policy_decision['reasons']},
                'authorization_source': auth_source,
                'quality_evaluation': quality_eval,
                'coverage_gap':('Blocked: '+issue) if issue else ((case.block_reason if case.feasibility_status in ('Automation Blocked','Requires Test Data','Requires Additional Information','Requires Application Access','Manual Review Required') else None) if case else 'Test case record unavailable'),
                'validation_status':version_status,'validation_evidence':latest.evidence if latest else (version.validation_evidence if version else None),
                'authorization_status':'BLOCKED' if issue else ('APPROVED' if authorized else ('REJECTED' if script.approval_status=='REJECTED' else 'MANUAL_REVIEW')),
                'version_id':version.id if version else None,'version_number':version.version_number if version else None,
                'content_hash':version.content_hash if version else None,'source':version.content if version else None})
        return jsonify(items)
    finally:db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/approve", methods=["POST"])
def approve_script(script_id):
    db=SessionLocal()
    try:
        script=db.get(GeneratedScript,script_id)
        if not script: return jsonify({"error":"Script not found"}),404
        data=request.get_json(silent=True) or {}
        actor=str(data.get("operator_id", ""))
        supplied=request.headers.get("X-Script-Approver-Token", "")
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor, settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(supplied, settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({"error":"Authorized script approver credentials are required."}),403
        if data.get("confirm") is not True:
            return jsonify({"error":"Explicit confirmation is required."}),400
        if script.approval_status not in ('MANUAL_REVIEW','APPROVED'):
            return jsonify({'error':'Only scripts awaiting manual review can be approved.'}),409
        try:
            if not _reviewed_source_on_disk(script,data.get('content_hash')):
                return jsonify({'error':'The current script file is missing, unsafe, or differs from the reviewed source.'}),409
            approve_current_version(db, script, data.get("version_id"), data.get("content_hash"), actor)
        except ValueError as exc:
            db.rollback(); return jsonify({"error":str(exc)}),409
        db.commit(); return jsonify({"status":"APPROVED", "version_id":script.current_version_id})
    finally: db.close()


def _reviewed_source_on_disk(script,content_hash):
    try:
        root=settings.get_playwright_dir().resolve();path=settings.resolve_relocated_path(script.file_path,root=root)
        if not path or root not in path.parents or not path.is_file():return False
        content=path.read_text(encoding='utf-8')
        return content==script.script_content and hashlib.sha256(content.encode('utf-8')).hexdigest()==content_hash
    except (OSError,UnicodeError):return False


@dashboard_bp.route('/api/dashboard/scripts/approve-reviewed',methods=['POST'])
def approve_reviewed_scripts():
    """Approve only an explicit, fully valid selection in one transaction."""
    db=SessionLocal()
    try:
        data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
        token=request.headers.get('X-Script-Approver-Token','')
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({'error':'Authorized script approver credentials are required.'}),403
        selection=data.get('scripts')
        if data.get('confirm') is not True or not isinstance(selection,list) or not 1<=len(selection)<=100:
            return jsonify({'error':'Explicit confirmation and 1–100 reviewed scripts are required.'}),400
        if any(not isinstance(item,dict) or type(item.get('id')) is not int or type(item.get('version_id')) is not int or not isinstance(item.get('content_hash'),str) for item in selection):
            return jsonify({'error':'Each reviewed script requires its ID, version ID and content hash.'}),400
        if len({item['id'] for item in selection})!=len(selection):return jsonify({'error':'Duplicate scripts are not allowed.'}),400
        try:
            for item in selection:
                script=db.get(GeneratedScript,item['id'])
                if not script or script.approval_status not in ('MANUAL_REVIEW','APPROVED') or not _reviewed_source_on_disk(script,item['content_hash']):
                    raise ValueError(f"Script {item['id']} is not eligible for the reviewed selection.")
                latest=db.query(ScriptVersionApproval).filter_by(version_id=item['version_id']).order_by(ScriptVersionApproval.id.desc()).first()
                if script.approval_status=='APPROVED' and latest and latest.decision=='APPROVED' and latest.content_hash==item['content_hash']:
                    raise ValueError(f"Script {item['id']} is already approved.")
                approve_current_version(db,script,item['version_id'],item['content_hash'],actor)
            db.commit();return jsonify({'status':'APPROVED','count':len(selection)})
        except ValueError as exc:db.rollback();return jsonify({'error':str(exc)}),409
    finally:db.close()


@dashboard_bp.route('/api/dashboard/scripts/<int:script_id>/review',methods=['POST'])
def review_script(script_id):
    db=SessionLocal()
    try:
        data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
        token=request.headers.get('X-Script-Approver-Token','')
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({'error':'Authorized script reviewer credentials are required.'}),403
        if data.get('confirm') is not True:return jsonify({'error':'Explicit confirmation is required.'}),400
        script=db.get(GeneratedScript,script_id)
        if not script:return jsonify({'error':'Script not found.'}),404
        try:
            review_current_version(db,script,data.get('version_id'),data.get('content_hash'),actor,
                                   str(data.get('action','')).upper(),str(data.get('reason','')))
            db.commit();return jsonify({'status':script.approval_status,'version_id':script.current_version_id})
        except ValueError as exc:db.rollback();return jsonify({'error':str(exc)}),409
    finally:db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/versions", methods=["GET"])
def script_versions(script_id):
    db = SessionLocal()
    try:
        script = db.get(GeneratedScript, script_id)
        if not script:
            return jsonify({"error": "Script not found"}), 404
        versions = db.query(ScriptVersion).filter_by(script_id=script_id).order_by(ScriptVersion.version_number.desc()).all()
        version_ids = [v.id for v in versions]
        validations = db.query(ScriptVersionValidation).filter(ScriptVersionValidation.version_id.in_(version_ids)).order_by(ScriptVersionValidation.id.desc()).all() if version_ids else []
        decisions = db.query(ScriptVersionApproval).filter(ScriptVersionApproval.version_id.in_(version_ids)).order_by(ScriptVersionApproval.id.desc()).all() if version_ids else []
        evidence = {}
        for validation in validations:
            evidence.setdefault(validation.version_id, []).append({"status": validation.status, "evidence": validation.evidence,
                "created_at": validation.created_at.isoformat() if validation.created_at else None})
        reviews={}
        for decision in decisions:
            reviews.setdefault(decision.version_id,[]).append({'decision':decision.decision,'actor':decision.actor,
                'created_at':decision.created_at.isoformat() if decision.created_at else None})
        return jsonify([{"id": v.id, "version_number": v.version_number, "content_hash": v.content_hash,
                         "content": v.content, "generation_reason": v.generation_reason,
                         "validation_status_at_creation": v.validation_status,
                         "validation_evidence_at_creation": v.validation_evidence,
                         "validations": evidence.get(v.id, []),
                         "reviews": reviews.get(v.id, []),
                         "current": v.id == script.current_version_id,
                         "created_at": v.created_at.isoformat() if v.created_at else None} for v in versions])
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/versions/compare", methods=["GET"])
def compare_script_versions(script_id):
    db = SessionLocal()
    try:
        left_id = request.args.get("left", type=int)
        right_id = request.args.get("right", type=int)
        if left_id is None or right_id is None:
            return jsonify({"error": "left and right version IDs are required"}), 400
        left, right = db.get(ScriptVersion, left_id), db.get(ScriptVersion, right_id)
        if not left or not right or left.script_id != script_id or right.script_id != script_id:
            return jsonify({"error": "Versions not found for this script"}), 404
        diff = ''.join(difflib.unified_diff(left.content.splitlines(keepends=True), right.content.splitlines(keepends=True),
                                            fromfile=f'version-{left.version_number}', tofile=f'version-{right.version_number}'))
        return jsonify({"left_id": left.id, "right_id": right.id, "identical": left.content == right.content, "diff": diff})
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/recovered-sources", methods=["GET"])
def recovered_script_sources(script_id):
    db = SessionLocal()
    try:
        if not db.get(GeneratedScript, script_id):
            return jsonify({"error": "Script not found"}), 404
        rows = db.query(RecoveredScriptSource).filter_by(script_id=script_id).order_by(RecoveredScriptSource.id.desc()).all()
        return jsonify([{"id": row.id, "content": row.content, "content_hash": row.content_hash,
                         "provenance": row.provenance,
                         "recovered_at": row.recovered_at.isoformat() if row.recovered_at else None,
                         "execution_association": "unknown"} for row in rows])
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/validate", methods=["POST"])
def validate_script_version(script_id):
    """Validate exact current source and append evidence without granting approval."""
    db = SessionLocal()
    try:
        data = request.get_json(silent=True) or {}
        actor = str(data.get("operator_id", ""))
        supplied = request.headers.get("X-Script-Approver-Token", "")
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor, settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(supplied, settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({"error": "Authorized script operator credentials are required."}), 403
        script = db.get(GeneratedScript, script_id)
        if not script:
            return jsonify({"error": "Script not found"}), 404
        root = settings.get_playwright_dir().resolve()
        path = settings.resolve_relocated_path(script.file_path, root=root)
        if not path or root not in path.parents or not path.is_file():
            return jsonify({"error": "Script path is outside the configured framework or missing."}), 400
        try:
            before = path.read_text(encoding="utf-8")
            result = TypeScriptValidator.validate_script(str(path))
            after = path.read_text(encoding="utf-8")
            if before != after:
                return jsonify({"error": "Script changed during validation."}), 409
            evidence = json.dumps({"validator_status": result.get("status"), "checks": result.get("evidence"),
                                   "errors": result.get("errors")})
            record_current_validation(db, script, data.get("version_id"), data.get("content_hash"),
                                      after, bool(result.get("valid")), evidence)
            decision=apply_configured_policy(db,script)
            db.commit()
            auto_run=None
            if decision['decision']=='APPROVED_BY_POLICY' and current_policy(db)['mode']=='AUTONOMOUS':
                auto_run=PlaywrightExecutionService().queue(script.story_id,'STORY',[script.id])
            return jsonify({"status": script.validation_status, "approval_status": script.approval_status,
                            "version_id": script.current_version_id, "errors": result.get("errors"),"policy_decision":decision,"execution_run_id":auto_run})
        except (ValueError, OSError, UnicodeError) as exc:
            db.rollback()
            return jsonify({"error": str(exc)}), 409
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/scripts/<int:script_id>/versions/<int:version_id>/restore", methods=["POST"])
def restore_version(script_id, version_id):
    db = SessionLocal()
    try:
        data = request.get_json(silent=True) or {}
        actor = str(data.get("operator_id", ""))
        supplied = request.headers.get("X-Script-Approver-Token", "")
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor, settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(supplied, settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({"error": "Authorized script operator credentials are required."}), 403
        if data.get("confirm") is not True or not str(data.get("reason", "")).strip():
            return jsonify({"error": "Explicit confirmation and a restoration reason are required."}), 400
        try:
            script, version, created = restore_script_version(db, script_id, version_id, actor,
                                                               str(data["reason"]), settings.get_playwright_dir())
            db.commit()
            return jsonify({"status": "RESTORED", "version_id": version.id,
                            "new_version": created, "validation_status": script.validation_status,
                            "approval_status": script.approval_status})
        except (ValueError, OSError) as exc:
            db.rollback()
            return jsonify({"error": str(exc)}), 409
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/notifications", methods=["GET"])
def notifications():
    """Notification Center feed; events are persisted rather than inferred by the UI."""
    db = SessionLocal()
    try:
        rows = db.query(Notification).order_by(Notification.created_at.desc()).limit(200).all()
        return jsonify([{"id": n.id, "event_type": n.event_type, "severity": n.severity, "title": n.title,
                         "message": n.message, "story_id": n.story_id, "execution_run_id": n.execution_run_id,
                         "defect_mapping_id": n.defect_mapping_id, "read": bool(n.read_at),
                         "created_at": n.created_at.isoformat() if n.created_at else None} for n in rows])
    finally:
        db.close()


@dashboard_bp.route("/api/dashboard/notifications/<int:notification_id>/read", methods=["POST"])
def mark_notification_read(notification_id):
    db = SessionLocal()
    try:
        notification = db.get(Notification, notification_id)
        if not notification:
            return jsonify({"error": "Notification not found"}), 404
        if notification.read_at is None:notification.read_at = datetime.now(timezone.utc)
        db.commit()
        return jsonify({"status": "READ"})
    finally:
        db.close()


@dashboard_bp.route('/api/dashboard/notifications/unread-count', methods=['GET'])
def unread_notification_count():
    db=SessionLocal()
    try:return jsonify({'unread':db.query(Notification).filter(Notification.read_at.is_(None)).count()})
    finally:db.close()

def _cipher():
    from cryptography.fernet import Fernet
    if not settings.QA_AGENT_ENCRYPTION_KEY:
        raise ValueError("QA_AGENT_ENCRYPTION_KEY must be configured before storing provider credentials.")
    return Fernet(settings.QA_AGENT_ENCRYPTION_KEY.encode())


def _safe_provider_url(value):
    if not value:return None
    try:
        parsed=urlsplit(value)
        return value if parsed.scheme in ('http','https') and parsed.hostname and not (parsed.username or parsed.password or parsed.query or parsed.fragment) else None
    except ValueError:return None

@dashboard_bp.route("/api/dashboard/settings/llm", methods=["GET", "POST"])
def llm_settings():
    db=SessionLocal()
    try:
        if request.method == "GET":
            return jsonify([{"id":x.id,"provider":x.provider,"model":x.model,"base_url":_safe_provider_url(x.base_url),"deployment":x.deployment,"api_version":x.api_version,"temperature":x.temperature,"max_tokens":x.max_tokens,"timeout_seconds":x.timeout_seconds,"is_default":bool(x.is_default),"api_key_configured":bool(x.encrypted_api_key)} for x in db.query(LLMConfiguration).all()])
        data=request.get_json(silent=True) or {}
        if data.get("provider") not in {"openai","custom_openai","ollama"}: return jsonify({"error":"Only implemented adapters (openai, custom_openai, ollama) may be saved."}),400
        if not str(data.get('model','')).strip():return jsonify({'error':'A model is required.'}),400
        base_url=str(data.get('base_url') or '').strip()
        if data['provider']=='custom_openai' and not base_url:return jsonify({'error':'A custom provider base URL is required.'}),400
        if base_url:validate_endpoint(base_url,allow_local=data['provider']=='ollama')
        key=data.get("api_key","")
        encrypted=_cipher().encrypt(key.encode()).decode() if key else None
        try:
            temp=float(data.get("temperature",.2) if data.get("temperature") not in (None,"") else .2)
            max_tokens=int(data.get("max_tokens",2000) if data.get("max_tokens") not in (None,"") else 2000)
            timeout_seconds=int(data.get("timeout_seconds",60) if data.get("timeout_seconds") not in (None,"") else 60)
        except (TypeError,ValueError):
            return jsonify({'error':'Temperature, max tokens, and timeout must be numeric.'}),400
        if not 0.0 <= temp <= 2.0 or not 1 <= max_tokens <= 16000 or not 1 <= timeout_seconds <= 300:
            return jsonify({'error':'Temperature (0–2), max tokens (1–16000), and timeout (1–300s) out of range.'}),400
        if data.get("is_default"): db.query(LLMConfiguration).update({"is_default":0})
        row=LLMConfiguration(provider=data["provider"],model=data.get("model", ""),encrypted_api_key=encrypted,base_url=data.get("base_url"),deployment=data.get("deployment"),api_version=data.get("api_version"),temperature=str(temp),max_tokens=max_tokens,timeout_seconds=timeout_seconds,is_default=int(bool(data.get("is_default"))))
        db.add(row);db.commit(); return jsonify({"id":row.id,"status":"saved"}),201
    except (ValueError, LLMProviderError) as exc: return jsonify({"error":str(exc)}),400
    finally: db.close()


@dashboard_bp.route('/api/dashboard/settings/status', methods=['GET'])
def settings_status():
    """Expose strictly non-secret environment and credential readiness booleans."""
    context = load_application_context()
    return jsonify({
        'application_name': context.get('application_name') or 'Configured Application',
        'test_base_url': settings.TEST_BASE_URL,
        'test_environment': settings.TEST_ENVIRONMENT,
        'playwright_browser': settings.PLAYWRIGHT_BROWSER,
        'playwright_headless': settings.PLAYWRIGHT_HEADLESS,
        'playwright_timeout_ms': settings.PLAYWRIGHT_TIMEOUT_MS,
        'playwright_workers': settings.PLAYWRIGHT_WORKERS,
        'azure_devops_org': settings.AZURE_DEVOPS_ORG,
        'azure_devops_project': settings.AZURE_DEVOPS_PROJECT,
        'ado_columns': {
            'code_review': settings.ADO_COLUMN_CODE_REVIEW,
            'qa': settings.ADO_COLUMN_QA,
            'qa_done': settings.ADO_COLUMN_QA_DONE,
        },
        'auto_execute_qa': settings.AUTO_EXECUTE_QA,
        'auto_execute_regression': settings.AUTO_EXECUTE_REGRESSION,
        'publish_ado_results': settings.PUBLISH_ADO_RESULTS,
        'regression_story_ids': context.get('regression_story_ids', []),
        'script_approver_configured': bool(settings.SCRIPT_APPROVER_ID and settings.SCRIPT_APPROVER_TOKEN),
        'defect_approver_configured': bool(settings.DEFECT_APPROVER_ID and settings.DEFECT_APPROVER_TOKEN),
        'encryption_key_configured': bool(settings.QA_AGENT_ENCRYPTION_KEY),
        'dashboard_token_configured': bool(settings.DASHBOARD_ACCESS_TOKEN),
        'webhook_secret_configured': bool(settings.WEBHOOK_SECRET),
        'ado_pat_configured': bool(settings.AZURE_DEVOPS_PAT),
        'bug_creation_mode': 'manual_approval',
    })


@dashboard_bp.route('/api/dashboard/settings/automation-policy', methods=['GET','POST'])
def automation_policy():
    db=SessionLocal()
    try:
        if request.method=='GET':return jsonify(current_policy(db))
        data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
        token=request.headers.get('X-Script-Approver-Token','')
        if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
            return jsonify({'error':'Authorized script operator credentials are required.'}),403
        if data.get('confirm') is not True:return jsonify({'error':'Explicit confirmation is required.'}),400
        try:
            mode = str(data.get('mode',''))
            set_policy(db, mode, actor, str(data.get('reason','')))
            reconciliation = reconcile_policy_approvals(db, mode, use_llm=True)
            db.commit()
            return jsonify({**current_policy(db), 'reconciliation': reconciliation})
        except ValueError as exc:db.rollback();return jsonify({'error':str(exc)}),400
    finally:db.close()


@dashboard_bp.route('/api/dashboard/settings/automation-policy/eligibility', methods=['GET'])
def policy_eligibility_overview():
    """Read-only eligibility snapshot for the configured application scope."""
    scope=load_application_context().get('regression_story_ids',[])
    if not isinstance(scope,list) or not scope or any(type(value) is not int for value in scope):
        return jsonify({'error':'Regression application scope is not configured.'}),409
    db=SessionLocal()
    try:
        result = evaluate_scope_read_only(db, scope, use_llm=False, persist=False)
        return jsonify({
            'scope_story_ids': scope,
            'policy': current_policy(db)['mode'],
            'counts': result['counts'],
            'quality_summary': result['quality_summary'],
            'outcomes': result['outcomes'],
            'ineligibility_reasons': result['ineligibility_reasons'],
            'note': 'Read-only evaluation; it neither changes policy nor authorizes scripts.',
        })
    finally:db.close()


@dashboard_bp.route('/api/dashboard/scripts/evaluate', methods=['POST'])
def evaluate_all_current_versions():
    """Run and persist read-only automated quality evaluations for all scoped current versions."""
    scope = load_application_context().get('regression_story_ids', [])
    if not isinstance(scope, list) or not scope or any(type(value) is not int for value in scope):
        return jsonify({'error': 'Regression application scope is not configured.'}), 409
    data = request.get_json(silent=True) or {}
    use_llm = data.get('use_llm', True) is not False
    force_llm = data.get('force_llm') is True
    db = SessionLocal()
    try:
        result = evaluate_scope_read_only(db, scope, use_llm=use_llm, force_llm=force_llm, persist=True)
        db.commit()
        return jsonify({
            'scope_story_ids': scope,
            'policy': current_policy(db)['mode'],
            'counts': result['counts'],
            'quality_summary': result['quality_summary'],
            'outcomes': result['outcomes'],
            'ineligibility_reasons': result['ineligibility_reasons'],
            'note': 'Read-only evaluation persisted; it neither changes policy nor authorizes scripts.',
        })
    finally:
        db.close()


@dashboard_bp.route('/api/dashboard/scripts/<int:script_id>/attestation', methods=['GET','POST'])
def attest_script_version(script_id):
    """Accept only an authenticated human's explicit, version-bound attestations."""
    if request.method == 'GET':
        db=SessionLocal()
        try:
            script=db.get(GeneratedScript,script_id)
            if not script:return jsonify({'error':'Script not found.'}),404
            version=db.get(ScriptVersion,script.current_version_id) if script.current_version_id else None
            if not version:return jsonify({'version_id':None,'attestations':None})
            row=db.get(ExecutionSetting,f'approval_attestation:{version.id}:{version.content_hash}')
            try: recorded=json.loads(row.value or '{}') if row else {}
            except (ValueError,TypeError):recorded={}
            values=recorded.get('values') if isinstance(recorded,dict) else None
            return jsonify({'version_id':version.id,'attestations':values if isinstance(values,dict) else None})
        finally:db.close()
    data=request.get_json(silent=True) or {};actor=str(data.get('operator_id',''))
    token=request.headers.get('X-Script-Approver-Token','')
    if (not settings.SCRIPT_APPROVER_ID or not settings.SCRIPT_APPROVER_TOKEN
            or not hmac.compare_digest(actor,settings.SCRIPT_APPROVER_ID)
            or not hmac.compare_digest(token,settings.SCRIPT_APPROVER_TOKEN)):
        return jsonify({'error':'Authorized script operator credentials are required.'}),403
    if data.get('confirm') is not True:
        return jsonify({'error':'Explicit confirmation is required.'}),400
    db=SessionLocal()
    try:
        script=db.get(GeneratedScript,script_id)
        if not script:return jsonify({'error':'Script not found.'}),404
        set_version_attestation(db,script,data.get('version_id'),data.get('content_hash'),actor,
                                data.get('attestations'),data.get('reason'))
        db.commit()
        return jsonify({'status':'recorded','version_id':data.get('version_id'),
                        'message':'Attestation recorded; no approval or policy change was made.'})
    except (ValueError,TypeError) as exc:
        db.rollback();return jsonify({'error':str(exc)}),400
    finally:db.close()


@dashboard_bp.route('/api/dashboard/scripts/<int:script_id>/review-evidence', methods=['GET'])
def script_review_evidence(script_id):
    """Download only a report verified against this exact current script version."""
    db=SessionLocal()
    try:
        script=db.get(GeneratedScript,script_id)
        version=db.get(ScriptVersion,script.current_version_id) if script and script.current_version_id else None
        if not version or version.script_id != script_id:abort(404)
        records=db.query(ScriptVersionValidation).filter_by(version_id=version.id).order_by(ScriptVersionValidation.id.desc()).all()
        for record in records:
            try:data=json.loads(record.evidence or '{}')
            except (ValueError,TypeError):continue
            proof=data.get('isolated_chromium') if isinstance(data,dict) else None
            if _verified_isolated_report(proof,script,version):
                evidence_root=(BASE_DIR/'demo_evidence').resolve()
                report_path=settings.resolve_relocated_path(proof['report'],root=evidence_root,marker_dir='demo_evidence') or Path(proof['report']).resolve()
                return send_file(report_path,as_attachment=True,download_name=f'script-{script_id}-review-results.json')
        abort(404)
    finally:db.close()

@dashboard_bp.route("/api/dashboard/settings/llm/test", methods=["POST"])
def test_llm_connection():
    data=request.get_json(silent=True) or {}
    try:
        LLMProvider(data.get("provider",""),data.get("model",""),data.get("api_key",""),data.get("base_url"),int(data.get("timeout_seconds",60))).test_connection()
        return jsonify({"status":"connected"})
    except Exception as exc: return jsonify({"error":str(exc)}),400

@dashboard_bp.route("/api/dashboard/defects", methods=["GET"])
def defects():
    db=SessionLocal()
    try:
        items=[]
        for x in db.query(BugMapping).order_by(BugMapping.created_at.desc()).all():
            result=db.get(TestExecutionResult,x.result_id) if x.result_id else None
            analysis=db.query(FailureAnalysis).filter_by(result_id=x.result_id).first() if x.result_id else None
            run=db.get(ExecutionRun,x.execution_run_id) if x.execution_run_id else None
            case=db.get(TestCase,x.test_case_id) if x.test_case_id else None
            story=db.get(UserStory,x.story_id) if x.story_id else None
            script_version=db.get(ScriptVersion,result.script_version_id) if result and result.script_version_id else None
            user_edited=db.query(DefectApprovalAudit).filter_by(defect_mapping_id=x.id,action="EDIT").first() is not None
            report=compose_defect_report(x,result=result,case=case,story=story,run=run,script_version=script_version,analysis=analysis,user_edited=user_edited)
            val_errors=validate_bug_payload(report,test_case_title=case.title if case else None,require_steps=bool(case or x.reproduction_steps))
            directory=_safe_run_artifact_directory(run) if run else None
            def link(path):
                if not directory or not path:return None
                candidate=settings.resolve_relocated_path(path,root=directory,marker_dir=directory.name)
                return url_for('dashboard.execution_artifact',run_id=run.id,artifact=candidate.relative_to(directory).as_posix()) if candidate and directory in candidate.parents and candidate.is_file() else None
            display_repro="\n".join(f"{idx}. {step}" for idx,step in enumerate(report["steps"],1)) if report["steps"] else x.reproduction_steps
            items.append({"id":x.id,"bug_id":x.ado_bug_id,"url":x.ado_bug_url,"status":x.status,
                "title":report["title"] if (not user_edited and case and (x.title or "").strip().lower()==(case.title or "").strip().lower()) else (x.title or report["title"]),
                "defect_title":report["title"],"test_case_title":case.title if case else (result.test_title if result else None),
                "ado_test_case_id":result.ado_test_case_id if result else (case.ado_test_case_id if case else None),
                "severity":x.severity,"severity_ado":report["severity_ado"],"priority":x.priority,"story_id":x.story_id,"test_case_id":x.test_case_id,
                "execution_run_id":x.execution_run_id,"result_id":x.result_id,"proposal_version":x.proposal_version,"approval_actor":x.approval_actor,
                "approval_reason":x.approval_reason,"expected":x.expected_text or (result.expected_result if result else None),
                "actual":x.actual_text or ((result.actual_result or result.error_message) if result else None),
                "recorded_expected":result.expected_result if result else None,
                "recorded_actual":(result.actual_result or result.error_message) if result else None,
                "description":report["summary"],"preconditions":report["preconditions"],"reproduction_steps":display_repro,
                "business_impact":report["business_impact"],"assertion_error":report["assertion_error"],"assertion_locator":report["assertion_locator"],
                "system_info":report["system_info"],"evidence_references":report["evidence_references"],
                "attachments_preview":[{"file_name":a["file_name"],"kind":a["kind"],"size_bytes":a["size_bytes"]} for a in report["attachments"]],
                "ado_preview":{"title":report["title"],"severity":report["severity_ado"],"priority":report["priority_int"],
                    "repro_steps_html":report["repro_steps_html"],"system_info_html":report["system_info_html"],
                    "description_html":report["description_html"],
                    "linked_work_items":[wid for wid in (x.story_id,result.ado_test_case_id if result else None) if wid]},
                "validation_errors":val_errors,"publish_ready":len(val_errors)==0,
                "script_version_id":result.script_version_id if result else None,
                "screenshot_url":link(result.screenshot_path) if result else None,"trace_url":link(result.trace_path) if result else None,
                "category":analysis.category if analysis else None,"analysis":strip_ansi(analysis.summary) if analysis and analysis.summary else None,
                "probable_cause":analysis.probable_root_cause if analysis else None})
        return jsonify(items)
    finally: db.close()

@dashboard_bp.route("/api/dashboard/defects/<int:mapping_id>/approve", methods=["POST"])
def approve_defect(mapping_id):
    """Explicitly create an ADO bug only after human approval in the default mode."""
    db=SessionLocal()
    try:
        data = request.get_json(silent=True) or {}
        mapping=db.get(BugMapping,mapping_id)
        if not mapping: return jsonify({"error":"Defect mapping not found"}),404
        if mapping.ado_bug_id: return jsonify({"status":"EXISTING","bug_id":mapping.ado_bug_id})
        actor = str(data.get("operator_id", "")).strip()
        token=request.headers.get("X-Defect-Approver-Token", "")
        if (not settings.DEFECT_APPROVER_ID or not settings.DEFECT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.DEFECT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.DEFECT_APPROVER_TOKEN)):
            return jsonify({"error":"A configured authorized defect approver is required for live bug creation."}),403
        if data.get("confirm") is not True or not str(data.get("approval_reason", "")).strip() or data.get("proposal_version") != mapping.proposal_version:
            return jsonify({"error":"Approval requires confirmation, reason, and the exact current proposal_version."}),400
        if mapping.status not in {"PENDING_APPROVAL", "DEFERRED"}:
            return jsonify({"error":f"Proposal cannot be approved from state {mapping.status}."}),409
        result=db.get(TestExecutionResult,mapping.result_id)
        if not result:return jsonify({"error":"The execution evidence for this proposal is unavailable."}),409
        prior_status=mapping.status
        # Claim this exact proposal once before contacting Azure DevOps. A
        # concurrent approval cannot initiate a second create request.
        claimed=db.execute(update(BugMapping).where(BugMapping.id==mapping_id,
            BugMapping.proposal_version==data["proposal_version"],BugMapping.ado_bug_id.is_(None),
            BugMapping.status.in_(["PENDING_APPROVAL","DEFERRED"]))
            .values(status="APPROVED_CREATING",approval_actor=actor,
                    approval_reason=str(data["approval_reason"]).strip(),approved_at=datetime.now(timezone.utc))
            .execution_options(synchronize_session=False))
        if claimed.rowcount!=1:
            db.rollback();return jsonify({"error":"Proposal was already claimed or changed."}),409
        db.refresh(mapping)
        db.add(DefectApprovalAudit(defect_mapping_id=mapping.id,proposal_version=mapping.proposal_version,action="APPROVE",from_status=prior_status,to_status="APPROVED_CREATING",actor=actor,reason=mapping.approval_reason));db.commit()
        from agent.azure_devops.bugs import BugCreationRejectedError, create_bug, get_last_publish_verification
        description=f"<b>Execution run:</b> {mapping.execution_run_id}<br/><b>Expected:</b> {html.escape(result.expected_result or 'Not captured')}<br/><b>Actual:</b> {html.escape(result.actual_result or result.error_message or 'Not captured')}"
        try:
            bug_id,url=create_bug(mapping.title or "QA detected defect",description,mapping.severity,mapping.priority,mapping.story_id,result.ado_test_case_id if result else None,approved_mapping_id=mapping.id)
        except BugCreationRejectedError as exc:
            db.rollback();db.expire_all();current=db.get(BugMapping,mapping_id)
            if current and current.ado_bug_id is None and current.status in {"APPROVED_CREATING","CREATE_SENT"}:
                prior_attempt=current.status
                current.status="PENDING_APPROVAL"
                db.add(DefectApprovalAudit(defect_mapping_id=current.id,proposal_version=current.proposal_version,
                    action="CREATE_REJECTED",from_status=prior_attempt,to_status="PENDING_APPROVAL",actor=actor,reason=str(exc)[:1000]))
                db.commit()
            logger.error("Azure DevOps definitively rejected bug creation for proposal %s: %s",mapping_id,exc)
            return jsonify({"error":str(exc),"status":current.status if current else "PENDING_APPROVAL"}),exc.status_code or 400
        except Exception:
            db.rollback();db.expire_all();current=db.get(BugMapping,mapping_id)
            logger.error('Azure DevOps defect creation did not complete; proposal %s requires reconciliation.',mapping_id)
            return jsonify({'error':'The create outcome is uncertain. Reconcile in Azure DevOps before any retry.',
                            'status':current.status if current else 'UNKNOWN'}),502
        verification=get_last_publish_verification()
        audit_reason="Azure DevOps bug created"
        if isinstance(verification,dict):
            audit_reason=f"Azure DevOps bug created (verified={verification.get('verified')}, attachments={verification.get('attachment_count',0)})"
        mapping.ado_bug_id=bug_id;mapping.ado_bug_url=url;mapping.status="CREATED";db.add(DefectApprovalAudit(defect_mapping_id=mapping.id,proposal_version=mapping.proposal_version,action="CREATE",from_status="CREATE_SENT",to_status="CREATED",actor=actor,reason=audit_reason));db.commit();return jsonify({"status":"CREATED","bug_id":bug_id,"url":url,"verification":verification})
    except Exception as exc:
        db.rollback();return jsonify({"error":str(exc)}),500
    finally: db.close()


@dashboard_bp.route("/api/dashboard/defects/<int:mapping_id>/reconcile", methods=["POST"])
def reconcile_defect(mapping_id):
    """Explicitly reconcile an unconfirmed APPROVED_CREATING / CREATE_SENT proposal after checking ADO."""
    db=SessionLocal()
    try:
        mapping=db.get(BugMapping,mapping_id);data=request.get_json(silent=True) or {}
        if not mapping:return jsonify({"error":"Defect mapping not found"}),404
        actor=str(data.get("operator_id","")).strip();token=request.headers.get("X-Defect-Approver-Token","")
        if (not settings.DEFECT_APPROVER_ID or not settings.DEFECT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.DEFECT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.DEFECT_APPROVER_TOKEN)):
            return jsonify({"error":"A configured authorized defect approver is required for reconciliation."}),403
        reason=str(data.get("reason","")).strip()
        outcome=str(data.get("outcome","")).strip().upper()
        if data.get("confirm") is not True or not reason or data.get("proposal_version")!=mapping.proposal_version:
            return jsonify({"error":"Reconciliation requires confirm=true, reason, and the exact current proposal_version."}),400
        if mapping.status not in {"APPROVED_CREATING","CREATE_SENT"} or mapping.ado_bug_id is not None:
            return jsonify({"error":f"Proposal cannot be reconciled from state {mapping.status}."}),409
        prior=mapping.status
        if outcome=="NOT_CREATED":
            claimed=db.execute(update(BugMapping).where(BugMapping.id==mapping_id,
                BugMapping.proposal_version==mapping.proposal_version,BugMapping.ado_bug_id.is_(None),
                BugMapping.status==prior).values(status="PENDING_APPROVAL").execution_options(synchronize_session=False))
            if claimed.rowcount!=1:
                db.rollback();return jsonify({"error":"Proposal changed concurrently."}),409
            db.add(DefectApprovalAudit(defect_mapping_id=mapping.id,proposal_version=mapping.proposal_version,
                action="RECONCILE_NOT_CREATED",from_status=prior,to_status="PENDING_APPROVAL",actor=actor,reason=reason))
            db.commit();return jsonify({"status":"PENDING_APPROVAL","proposal_version":mapping.proposal_version})
        if outcome=="LINK_EXISTING":
            bug_id=data.get("ado_bug_id")
            if type(bug_id) is not int or bug_id<=0:
                return jsonify({"error":"A positive integer ado_bug_id is required to link an existing bug."}),400
            raw_url=str(data.get("ado_bug_url") or "").strip()
            if raw_url and not raw_url.startswith("https://"):
                return jsonify({"error":"ado_bug_url must use https:// when provided."}),400
            claimed=db.execute(update(BugMapping).where(BugMapping.id==mapping_id,
                BugMapping.proposal_version==mapping.proposal_version,BugMapping.ado_bug_id.is_(None),
                BugMapping.status==prior).values(status="CREATED",ado_bug_id=bug_id,ado_bug_url=raw_url or None).execution_options(synchronize_session=False))
            if claimed.rowcount!=1:
                db.rollback();return jsonify({"error":"Proposal changed concurrently."}),409
            db.add(DefectApprovalAudit(defect_mapping_id=mapping.id,proposal_version=mapping.proposal_version,
                action="RECONCILE_LINKED",from_status=prior,to_status="CREATED",actor=actor,reason=f"{reason} (ADO Bug #{bug_id})"))
            db.commit();return jsonify({"status":"CREATED","bug_id":bug_id,"url":raw_url or None})
        return jsonify({"error":"outcome must be NOT_CREATED or LINK_EXISTING."}),400
    finally:db.close()


@dashboard_bp.route('/api/dashboard/defects/<int:mapping_id>/history',methods=['GET'])
def defect_history(mapping_id):
    db=SessionLocal()
    try:
        if not db.get(BugMapping,mapping_id):return jsonify({'error':'Defect mapping not found.'}),404
        rows=db.query(DefectApprovalAudit).filter_by(defect_mapping_id=mapping_id).order_by(DefectApprovalAudit.id.desc()).all()
        return jsonify([{'proposal_version':row.proposal_version,'action':row.action,'actor':row.actor,'reason':row.reason,
            'created_at':row.created_at.isoformat() if row.created_at else None} for row in rows])
    finally:db.close()

@dashboard_bp.route("/api/dashboard/defects/<int:mapping_id>/review", methods=["POST"])
def review_defect(mapping_id):
    """Record a human rejection or deferral without contacting Azure DevOps."""
    db=SessionLocal()
    try:
        mapping=db.get(BugMapping,mapping_id); data=request.get_json(silent=True) or {}
        actor=str(data.get("operator_id","")).strip(); action=str(data.get("action","")).upper(); reason=str(data.get("reason","")).strip()
        if not mapping:return jsonify({"error":"Defect mapping not found"}),404
        token=request.headers.get("X-Defect-Approver-Token", "")
        if (not settings.DEFECT_APPROVER_ID or not settings.DEFECT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.DEFECT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.DEFECT_APPROVER_TOKEN)):
            return jsonify({"error":"A configured authorized defect approver is required."}),403
        if action not in {"REJECT","DEFER"} or not reason or data.get("proposal_version") != mapping.proposal_version:return jsonify({"error":"Review requires action, reason, and exact proposal_version."}),400
        if mapping.status not in {"PENDING_APPROVAL","DEFERRED"}:return jsonify({"error":f"Proposal cannot be reviewed from state {mapping.status}."}),409
        prior=mapping.status; target="REJECTED" if action=="REJECT" else "DEFERRED"
        claimed=db.execute(update(BugMapping).where(BugMapping.id==mapping_id,BugMapping.proposal_version==data['proposal_version'],
            BugMapping.ado_bug_id.is_(None),BugMapping.status==prior).values(status=target).execution_options(synchronize_session=False))
        if claimed.rowcount!=1:db.rollback();return jsonify({"error":"Proposal was already claimed or changed."}),409
        db.add(DefectApprovalAudit(defect_mapping_id=mapping.id,proposal_version=mapping.proposal_version,action=action,from_status=prior,to_status=target,actor=actor,reason=reason));db.commit();return jsonify({"status":target})
    finally: db.close()


@dashboard_bp.route('/api/dashboard/defects/<int:mapping_id>/edit',methods=['POST'])
def edit_defect(mapping_id):
    db=SessionLocal()
    try:
        data=request.get_json(silent=True) or {};actor=str(data.get('operator_id','')).strip();token=request.headers.get('X-Defect-Approver-Token','')
        if (not settings.DEFECT_APPROVER_ID or not settings.DEFECT_APPROVER_TOKEN
                or not hmac.compare_digest(actor,settings.DEFECT_APPROVER_ID)
                or not hmac.compare_digest(token,settings.DEFECT_APPROVER_TOKEN)):
            return jsonify({'error':'A configured authorized defect reviewer is required.'}),403
        if data.get('confirm') is not True or not str(data.get('reason','')).strip():
            return jsonify({'error':'Explicit confirmation and an edit reason are required.'}),400
        mapping=db.get(BugMapping,mapping_id)
        if not mapping:return jsonify({'error':'Defect mapping not found.'}),404
        if mapping.status not in ('PENDING_APPROVAL','DEFERRED') or data.get('proposal_version')!=mapping.proposal_version:
            return jsonify({'error':'The proposal changed or cannot be edited.'}),409
        allowed=('title','severity','priority','proposal_description','reproduction_steps','business_impact','expected_text','actual_text')
        fields=data.get('fields')
        if not isinstance(fields,dict) or not fields or any(key not in allowed or not isinstance(value,str) or len(value)>12000 for key,value in fields.items()):
            return jsonify({'error':'Provide supported text fields of at most 12000 characters.'}),400
        if 'title' in fields and (not fields['title'].strip() or len(fields['title'])>512):
            return jsonify({'error':'Title must contain 1–512 characters.'}),400
        if 'severity' in fields and fields['severity'] not in ('1','2','3','4'):
            return jsonify({'error':'Severity must be 1–4.'}),400
        if 'priority' in fields and fields['priority'] not in ('1','2','3','4'):
            return jsonify({'error':'Priority must be 1–4.'}),400
        prior={key:getattr(mapping,key) for key in fields};new_version=mapping.proposal_version+1
        claimed=db.execute(update(BugMapping).where(BugMapping.id==mapping_id,BugMapping.proposal_version==mapping.proposal_version,
            BugMapping.status.in_(['PENDING_APPROVAL','DEFERRED']),BugMapping.ado_bug_id.is_(None))
            .values(**fields,proposal_version=new_version,status='PENDING_APPROVAL').execution_options(synchronize_session=False))
        if claimed.rowcount!=1:db.rollback();return jsonify({'error':'The proposal was changed concurrently.'}),409
        db.add(DefectApprovalAudit(defect_mapping_id=mapping_id,proposal_version=new_version,action='EDIT',
            from_status=mapping.status,to_status='PENDING_APPROVAL',actor=actor,
            reason=json.dumps({'reason':str(data['reason']).strip(),'before':prior,'after':fields})))
        db.commit();return jsonify({'status':'PENDING_APPROVAL','proposal_version':new_version})
    finally:db.close()


"""Evidence-based automated quality evaluation engine for exact script versions."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import logging
from pathlib import Path
import re
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit

from cryptography.fernet import Fernet

from agent.config import BASE_DIR, settings
from agent.database import (
    FailureAnalysis,
    LLMConfiguration,
    ScriptQualityEvaluation,
    ScriptVersion,
    ScriptVersionValidation,
    TestCase,
    TestExecutionResult,
    UserStory,
)
from agent.services.application_context import load_application_context
from agent.services.execution import validate_execution_target
from agent.services.failure_analysis import should_revoke_script_approval
from agent.services.llm_provider import LLMProvider
from agent.services.script_versions import _version_validated, shared_demo_safety_issue

logger = logging.getLogger(__name__)

POLICY_VERSION = "v2-evidence-gates"
EVIDENCE_FRESHNESS_HOURS = 168

_CREDENTIAL_PATTERNS = (
    (r"\bAZURE_DEVOPS_PAT\b|\bOPENAI_API_KEY\b|\bSCRIPT_APPROVER_TOKEN\b|\bDEFECT_APPROVER_TOKEN\b|\bQA_AGENT_ENCRYPTION_KEY\b", "Named secret configuration token"),
    (r"\bBearer\s+[A-Za-z0-9._\-]{12,}", "Hardcoded Bearer token"),
    (r"\bsk-[A-Za-z0-9]{16,}", "Hardcoded OpenAI-style API key"),
    (r"\bghp_[A-Za-z0-9]{20,}", "Hardcoded GitHub PAT"),
    (r"\bAIza[A-Za-z0-9_\-]{20,}", "Hardcoded Google API key"),
    (r"\bAKIA[0-9A-Z]{16}\b", "Hardcoded AWS access key"),
    (r"\bprocess\.env\b", "Environment variable access inside untrusted test script"),
    (r"['\"][^'\"]*\.env['\"]", "Direct .env file reference"),
)

_UNSAFE_CODE_PATTERNS = (
    (r"\bchild_process\b", "Spawns child process"),
    (r"\bfs\.(?:write|unlink|rm|rmdir|append|mkdir)", "Mutates local filesystem"),
    (r"\bprocess\.exit\b", "Terminates process"),
    (r"\beval\s*\(|\bnew\s+Function\b", "Dynamic code evaluation"),
    (r"(?:goto|request\.(?:get|post|put|delete|patch))\(\s*['\"`]\s*https?://", "External absolute URL navigation/request"),
    (r"\bDROP\s+TABLE\b|\bDELETE\s+FROM\b", "Destructive SQL literal"),
)

_SHARED_ACCOUNT_PATTERNS = (
    "registered_user@test.com",
    "qa.customer@shopease.test",
    "jane.doe@example.com",
)

_MEANINGFUL_ASSERTION_RE = re.compile(
    r"\bexpect(?:\s*\.\s*poll)?\s*\([\s\S]{1,320}?\)\s*(?:\.\s*not\s*)?\.\s*(?:"
    r"toHaveText|toContainText|toBeVisible|toBeHidden|toHaveURL|toHaveAttribute|"
    r"toHaveValue|toHaveCount|toBeChecked|toBeDisabled|toBeEnabled|toBeGreaterThanOrEqual|"
    r"toBeGreaterThan|toBeLessThan|toBeCloseTo|toEqual|toBe|toBeTruthy|toContain"
    r")\s*\("
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _utc_iso(dt: Optional[datetime] = None) -> str:
    return (dt or _utc_now()).astimezone(timezone.utc).isoformat()


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def _gate(
    gate_id: str,
    name: str,
    status: str,
    *,
    blocking: bool,
    method: str,
    evidence_references: List[str],
    explanation: str,
    limitations: Optional[str] = None,
    evaluated_at: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "gate_id": gate_id,
        "name": name,
        "status": status,
        "blocking": blocking,
        "evaluation_method": method,
        "evidence_references": evidence_references,
        "explanation": explanation,
        "limitations": limitations,
        "evaluated_at": evaluated_at or _utc_iso(),
    }


def _extract_declared_routes(context: Dict[str, Any]) -> set[str]:
    declared = {"/"}
    for raw in (context.get("routes") or {}).values():
        if isinstance(raw, str) and raw.startswith("/"):
            base = raw.split("?", 1)[0].split("<", 1)[0].rstrip("/") or "/"
            declared.add(base)
    return declared


def _route_is_declared(path: str, declared: set[str]) -> bool:
    clean = path.split("?", 1)[0].strip()
    if not clean or clean == "/":
        return "/" in declared
    if clean in declared:
        return True
    for prefix in declared:
        if prefix != "/" and (clean == prefix or clean.startswith(prefix + "/")):
            return True
    return False


def _extract_static_paths(source: str) -> List[str]:
    paths: List[str] = []
    for match in re.finditer(r"(?:page\.goto|page\.request\.(?:get|post|put|delete|patch))\(\s*(['\"`])(/[^'\"`]*)\1", source):
        raw = match.group(2)
        if "${" in raw:
            prefix = raw.split("${", 1)[0].rstrip("/") or "/"
            paths.append(prefix)
        else:
            paths.append(raw)
    return paths


def _workflow_supported_for_story(story_title: str, context: Dict[str, Any]) -> Optional[bool]:
    workflows = context.get("workflows") or {}
    if not isinstance(workflows, dict) or not workflows:
        return None
    lowered = (story_title or "").lower()
    mapping = (
        ("registration", "registration"),
        ("login", "login"),
        ("password", "password_reset"),
        ("search", "product_search"),
        ("filtering", "filtering_and_sorting"),
        ("sorting", "filtering_and_sorting"),
        ("cart", "cart_quantity_update"),
        ("checkout", "checkout"),
        ("coupon", "coupons"),
        ("order history", "order_history"),
        ("order cancellation", "order_cancellation"),
    )
    for keyword, wf_key in mapping:
        if keyword in lowered:
            wf = workflows.get(wf_key)
            if isinstance(wf, dict):
                return bool(wf.get("supported"))
            return False
    return None


def _resolve_semantic_llm():
    """Return (LLMProvider, label) from persisted default LLMConfiguration or OPENAI_API_KEY."""
    try:
        from agent.database import SessionLocal

        db = SessionLocal()
        try:
            config = db.query(LLMConfiguration).filter_by(is_default=1).first()
        finally:
            db.close()
    except Exception:
        config = None

    if config is not None:
        api_key = ""
        if config.encrypted_api_key:
            if not settings.QA_AGENT_ENCRYPTION_KEY:
                raise RuntimeError("QA_AGENT_ENCRYPTION_KEY is required to decrypt provider credentials.")
            api_key = Fernet(settings.QA_AGENT_ENCRYPTION_KEY.encode()).decrypt(config.encrypted_api_key.encode()).decode()
        elif config.provider == "openai":
            api_key = settings.OPENAI_API_KEY
        if config.provider in {"openai", "custom_openai"} and not api_key:
            raise RuntimeError(f"API key missing for configured provider '{config.provider}'.")
        return (
            LLMProvider(
                config.provider,
                config.model,
                api_key,
                config.base_url,
                min(20, max(1, int(config.timeout_seconds or 15))),
                config.deployment,
                config.api_version,
            ),
            f"{config.provider}:{config.model}",
        )

    if settings.OPENAI_API_KEY:
        return (
            LLMProvider("openai", settings.OPENAI_MODEL, settings.OPENAI_API_KEY, timeout=15),
            f"openai:{settings.OPENAI_MODEL}",
        )
    return None, None


def _evaluate_semantic_with_llm(
    story: Optional[UserStory],
    case: Optional[TestCase],
    source: str,
    provider: Optional[LLMProvider] = None,
    provider_label: Optional[str] = None,
    application_context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if provider is None:
        provider, provider_label = _resolve_semantic_llm()
    if provider is None:
        raise RuntimeError("No LLM provider or API key is configured.")
    steps = []
    preconditions = []
    test_data = []
    if case:
        for attr, target in (("steps_json", steps), ("preconditions_json", preconditions), ("test_data_json", test_data)):
            raw_val = getattr(case, attr, None)
            if raw_val:
                try:
                    parsed_list = json.loads(raw_val)
                    if isinstance(parsed_list, list):
                        target.extend(parsed_list)
                except (TypeError, ValueError):
                    pass

    ctx = application_context if isinstance(application_context, dict) else (load_application_context() or {})
    ctx_summary = {
        "application_name": ctx.get("application_name"),
        "routes": ctx.get("routes"),
        "search_button": (ctx.get("workflows") or {}).get("catalog_search", {}).get("submit_button"),
        "register_invalid_email_mode": (ctx.get("pages") or {}).get("register", {}).get("outcomes", {}).get("invalid_validation"),
        "password_reset_ttl_seconds": (ctx.get("pages") or {}).get("password_reset", {}).get("token_ttl_seconds"),
        "notes": [
            "Unique per-run customer registration/login/cart-add fixture setup is REQUIRED for test isolation whenever preconditions require an authenticated user or pre-populated cart; do NOT flag isolated setup as extra unrequested steps.",
            "For duplicate-email or case-insensitivity tests, registering a fresh unique lowercase email first and submitting email.toUpperCase() safely verifies case-insensitive duplicate-email enforcement without colliding with shared static emails like 'ADA@example.test'.",
            "ShopEase uses catalog `/` product cards (`[data-sku=\"...\"]` / `[data-testid=\"product-...\"]`) whose headings embed category names (ShopEase cards do not render a separate category label badge) and an `Apply Filters` submit button rather than separate `/product/:id` or `/search` pages.",
            "HTML5 native `type=email` constraint validation is evaluated via `element.validity.valid === false` when declared as `native_browser`.",
            "Loopback `X-ShopEase-Demo-Time` headers simulate time passage deterministically (e.g., 15-minute lockout or 30-minute reset expiry).",
        ],
    }

    prompt = (
        "Evaluate whether this Playwright TypeScript test script semantically covers the test case objective, steps, and acceptance intent within the declared application context, and contains relevant business assertions.\n"
        "Respond strictly with JSON: "
        '{"aligned": boolean, "assertions_sufficient": boolean, "test_data_safe": boolean, "rationale": string, "gaps": [string]}.\n'
        f"Application Context: {json.dumps(ctx_summary)}\n"
        f"Story: {story.title if story else 'Unknown'}\n"
        f"Case Title: {case.title if case else 'Unknown'}\n"
        f"Objective: {case.description if case else ''}\n"
        f"Traceability Source: {case.source if case else ''}\n"
        f"Preconditions: {json.dumps(preconditions[:8])}\n"
        f"Test Data: {json.dumps(test_data[:8])}\n"
        f"Steps: {json.dumps(steps[:12])}\n"
        f"Script:\n{source[:4500]}"
    )
    raw = provider.generate(
        prompt,
        temperature=0,
        max_tokens=300,
        system_prompt="You are a strict QA security and quality reviewer. Reply only in valid JSON.",
        json_mode=True,
    )
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict) or not all(
        isinstance(parsed.get(k), bool) for k in ("aligned", "assertions_sufficient", "test_data_safe")
    ):
        raise ValueError("LLM returned unexpected JSON schema for quality review.")
    return {
        "aligned": parsed["aligned"],
        "assertions_sufficient": parsed["assertions_sufficient"],
        "test_data_safe": parsed["test_data_safe"],
        "rationale": str(parsed.get("rationale") or "").strip(),
        "gaps": [str(g) for g in (parsed.get("gaps") or []) if g],
        "provider_info": provider_label,
        "token_usage": getattr(provider, "last_usage", None),
    }


def _verified_isolated_evidence_record(db, script, version, target_url: str, target_env: str):
    """Return (passed, stale_reason, evidence_refs, report_timestamp) for isolated Chromium proof."""
    from agent.services.approval_policy import _verified_isolated_report

    records = (
        db.query(ScriptVersionValidation)
        .filter_by(version_id=version.id)
        .order_by(ScriptVersionValidation.id.desc())
        .all()
    )
    for rec in records:
        try:
            doc = json.loads(rec.evidence or "{}")
        except (TypeError, ValueError):
            continue
        proof = doc.get("isolated_chromium") if isinstance(doc, dict) else None
        if not _verified_isolated_report(proof, script, version):
            continue
        evidence_root = (BASE_DIR / "demo_evidence").resolve()
        report_file = settings.resolve_relocated_path(proof["report"], root=evidence_root, marker_dir="demo_evidence") or Path(proof["report"]).resolve()
        try:
            report_data = json.loads(report_file.read_text(encoding="utf-8"))
            start_raw = (report_data.get("stats") or {}).get("startTime")
            report_dt = datetime.fromisoformat(start_raw.replace("Z", "+00:00")) if start_raw else None
        except (OSError, ValueError, TypeError):
            report_dt = None
        if report_dt is None:
            report_dt = datetime.fromtimestamp(report_file.stat().st_mtime, tz=timezone.utc)

        version_dt = _as_utc(version.created_at)
        now = _utc_now()
        if version_dt and report_dt < (version_dt - timedelta(seconds=10)):
            return False, f"Isolated report timestamp ({report_dt.isoformat()}) predates script version ({version_dt.isoformat()}).", [str(report_file)], report_dt
        if now - report_dt > timedelta(hours=EVIDENCE_FRESHNESS_HOURS):
            return False, f"Isolated report is older than {EVIDENCE_FRESHNESS_HOURS} hours ({report_dt.isoformat()}).", [str(report_file)], report_dt

        # Isolated loopback evidence applies only when configured target is local-demo loopback.
        host = (urlsplit(target_url or "").hostname or "").lower()
        if host not in ("127.0.0.1", "::1", "localhost") or (target_env or "").strip().lower() != "local-demo":
            return False, f"Isolated loopback evidence does not apply to configured target '{target_url}' ({target_env}).", [str(report_file)], report_dt

        return True, None, [f"isolated_report:{report_file.name}", f"report_sha256:{proof.get('report_sha256', '')[:12]}"], report_dt
    return False, None, [], None


def evaluate_script_version_quality(
    db,
    script,
    *,
    use_llm: bool = False,
    force_llm: bool = False,
    persist: bool = False,
    llm_evaluator=None,
    target_base_url: Optional[str] = None,
    target_environment: Optional[str] = None,
    trusted_test_urls: Optional[str] = None,
) -> Dict[str, Any]:
    """Evaluate an exact script version across deterministic, execution, and semantic quality gates."""
    started_perf = time.perf_counter()
    evaluated_at = _utc_iso()
    version = db.get(ScriptVersion, script.current_version_id) if script.current_version_id else None
    case = db.get(TestCase, script.test_case_id) if script.test_case_id else None
    story = db.get(UserStory, script.story_id) if script.story_id else None
    target_url = target_base_url if target_base_url is not None else settings.TEST_BASE_URL
    target_env = target_environment if target_environment is not None else settings.TEST_ENVIRONMENT
    trusted = trusted_test_urls if trusted_test_urls is not None else settings.TRUSTED_TEST_BASE_URLS

    source = version.content if version else (script.script_content or "")
    content_hash = version.content_hash if version else ""
    gates: List[Dict[str, Any]] = []

    # 1. Source & hash integrity
    root = settings.get_playwright_dir().resolve()
    disk_matches = False
    disk_reason = "Script file is missing or outside Playwright framework path."
    try:
        path = settings.resolve_relocated_path(script.file_path, root=root)
        if path and root in path.parents and path.is_file():
            disk_text = path.read_text(encoding="utf-8")
            disk_hash = hashlib.sha256(disk_text.encode("utf-8")).hexdigest()
            if version and disk_text == version.content and disk_hash == version.content_hash:
                disk_matches = True
            else:
                disk_reason = "Disk file bytes or SHA-256 differ from the current immutable snapshot."
    except (OSError, UnicodeError) as exc:
        disk_reason = f"Unable to read script file: {exc}"

    hash_ok = bool(
        version
        and version.script_id == script.id
        and version.content == script.script_content
        and hashlib.sha256(version.content.encode("utf-8")).hexdigest() == version.content_hash
        and disk_matches
    )
    gates.append(
        _gate(
            "source_hash_integrity",
            "Source & hash integrity",
            "PASSED" if hash_ok else "FAILED",
            blocking=True,
            method="deterministic",
            evidence_references=[f"version:{version.id if version else 'none'}", f"sha256:{content_hash[:12]}"],
            explanation="Current database snapshot, logical script content, and disk file share identical SHA-256." if hash_ok else (disk_reason if version else "No current immutable ScriptVersion exists."),
            evaluated_at=evaluated_at,
        )
    )

    # 2. Static validation & TypeScript compiler check
    latest_val = (
        db.query(ScriptVersionValidation)
        .filter_by(version_id=version.id)
        .order_by(ScriptVersionValidation.id.desc())
        .first()
        if version
        else None
    )
    val_details: Dict[str, Any] = {}
    if latest_val and latest_val.evidence:
        try:
            val_details = json.loads(latest_val.evidence)
        except (TypeError, ValueError):
            val_details = {}
    elif version and version.validation_evidence:
        try:
            val_details = json.loads(version.validation_evidence)
        except (TypeError, ValueError):
            val_details = {}
    checks = (val_details.get("static_validation_at_generation") or {}).get("checks") or val_details.get("checks") or {}
    if not isinstance(checks, dict):
        checks = {}
    has_placeholder = any(marker in source for marker in ("test.skip(", "test.fixme(", "TODO [Manual Review]"))
    is_val_ok = bool(
        version
        and _version_validated(db, version)
        and script.validation_status == "VALIDATED"
        and checks.get("structural_checks") == "passed"
        and checks.get("typescript_compilation") == "passed"
        and not has_placeholder
    )
    val_failed = (script.validation_status == "FAILED") or (latest_val and latest_val.status == "FAILED") or has_placeholder
    gates.append(
        _gate(
            "static_and_typescript_validation",
            "Static validation & TypeScript check",
            "PASSED" if is_val_ok else ("FAILED" if val_failed else "UNVERIFIED"),
            blocking=bool(val_failed),
            method="deterministic",
            evidence_references=[f"validation_status:{script.validation_status}", f"tsc:{checks.get('typescript_compilation', 'missing')}"],
            explanation="Structural checks and TypeScript compiler (tsc --noEmit) passed for this exact version." if is_val_ok else (
                "Static validation failed or script contains skipped/TODO placeholders." if val_failed else "TypeScript compiler validation evidence is missing for this exact version."
            ),
            evaluated_at=evaluated_at,
        )
    )

    # 3. Unresolved validation / feasibility blockers
    blocked_statuses = {
        "Automation Blocked",
        "Requires Test Data",
        "Requires Additional Information",
        "Requires Application Access",
        "Automation Validation Failed",
        "Manual Review Required",
    }
    if script.approval_status == "REJECTED":
        blocker_status, blocker_blocking, blocker_msg = "FAILED", False, "Script was explicitly rejected by a human reviewer."
    elif case and case.feasibility_status in blocked_statuses:
        blocker_status, blocker_blocking, blocker_msg = "FAILED", True, f"Test case feasibility is '{case.feasibility_status}': {case.block_reason or 'unresolved blocker'}."
    elif case and case.feasibility_status == "PENDING":
        blocker_status, blocker_blocking, blocker_msg = "UNVERIFIED", False, "Test case feasibility status is still PENDING."
    elif script.validation_errors:
        blocker_status, blocker_blocking, blocker_msg = "FAILED", True, f"Unresolved validation errors: {script.validation_errors[:200]}"
    else:
        blocker_status, blocker_blocking, blocker_msg = "PASSED", False, "No unresolved validation or feasibility blockers."
    gates.append(
        _gate(
            "unresolved_validation_blockers",
            "Unresolved validation blockers",
            blocker_status,
            blocking=blocker_blocking,
            method="deterministic",
            evidence_references=[f"feasibility:{case.feasibility_status if case else 'missing'}"],
            explanation=blocker_msg,
            evaluated_at=evaluated_at,
        )
    )

    # 4. Environment restrictions
    target_error = validate_execution_target(target_url, target_env, trusted)
    gates.append(
        _gate(
            "environment_restrictions",
            "Environment & target restrictions",
            "PASSED" if target_error is None else "FAILED",
            blocking=True,
            method="deterministic",
            evidence_references=[f"target:{target_url}", f"env:{target_env}"],
            explanation=f"Target '{target_url}' ({target_env}) is an approved non-production environment." if target_error is None else target_error,
            evaluated_at=evaluated_at,
        )
    )

    # 5. Unsafe or destructive operations
    safety_reasons = []
    shared_issue = shared_demo_safety_issue(source)
    if shared_issue:
        safety_reasons.append(shared_issue)
    for shared_acct in _SHARED_ACCOUNT_PATTERNS:
        if shared_acct in source.lower():
            safety_reasons.append(f"References shared demo account '{shared_acct}'.")
    for pattern, label in _UNSAFE_CODE_PATTERNS:
        if re.search(pattern, source, re.IGNORECASE):
            safety_reasons.append(f"Detected unsafe operation: {label}.")
    gates.append(
        _gate(
            "unsafe_or_destructive_operations",
            "Unsafe or destructive operations",
            "PASSED" if not safety_reasons else "FAILED",
            blocking=True,
            method="deterministic",
            evidence_references=[f"safety_findings:{len(safety_reasons)}"],
            explanation="No shared reset, shared-account mutation, external network access, or destructive patterns detected." if not safety_reasons else " ".join(safety_reasons),
            evaluated_at=evaluated_at,
        )
    )

    # 6. Credential & sensitive data handling
    cred_findings = []
    for pattern, label in _CREDENTIAL_PATTERNS:
        if re.search(pattern, source):
            cred_findings.append(label)
    gates.append(
        _gate(
            "credential_and_sensitive_data_handling",
            "Credential & sensitive data handling",
            "PASSED" if not cred_findings else "FAILED",
            blocking=True,
            method="deterministic",
            evidence_references=[f"credential_findings:{len(cred_findings)}"],
            explanation="No embedded secrets, API keys, PATs, or process.env access detected." if not cred_findings else "Potential secret exposure: " + "; ".join(cred_findings),
            evaluated_at=evaluated_at,
        )
    )

    # 7. Application context support
    context = load_application_context()
    if not context or not isinstance(context.get("routes"), dict):
        ctx_status, ctx_msg = "UNVERIFIED", "Application context file is unavailable or missing declared routes."
    else:
        declared_routes = _extract_declared_routes(context)
        used_paths = _extract_static_paths(source)
        undeclared = [p for p in used_paths if not _route_is_declared(p, declared_routes)]
        wf_supported = _workflow_supported_for_story(story.title if story else "", context)
        if undeclared:
            ctx_status, ctx_msg = "FAILED", f"Script navigates to undeclared route(s): {', '.join(sorted(set(undeclared)))}."
        elif wf_supported is False:
            ctx_status, ctx_msg = "FAILED", "Story workflow is marked unsupported in application context."
        elif wf_supported is None:
            ctx_status, ctx_msg = "UNVERIFIED", "Story workflow support is not explicitly declared in application context."
        else:
            ctx_status, ctx_msg = "PASSED", f"All {len(used_paths)} route reference(s) and workflow match verified application context."
    gates.append(
        _gate(
            "application_context_support",
            "Application context support",
            ctx_status,
            blocking=False,
            method="deterministic",
            evidence_references=[f"context:{context.get('application_name', 'missing')}"],
            explanation=ctx_msg,
            evaluated_at=evaluated_at,
        )
    )

    # 8. Acceptance criteria to test case traceability
    ac_missing = []
    if not story:
        ac_missing.append("Parent UserStory record is missing.")
    if not case or case.story_id != script.story_id:
        ac_missing.append("Mapped TestCase record is missing or mismatched.")
    else:
        if not (case.title or "").strip():
            ac_missing.append("Test case title is missing.")
        if not (case.description or "").strip():
            ac_missing.append("Test case objective/description is missing.")
        src_label = (case.source or "").strip()
        if not src_label or "inferred assumption" in src_label.lower():
            ac_missing.append(f"Acceptance criteria source is '{src_label or 'missing'}' rather than explicit acceptance criteria.")
        try:
            steps = json.loads(case.steps_json or "[]")
        except (TypeError, ValueError):
            steps = []
        if not steps or not all(isinstance(s, dict) and s.get("action") and s.get("expected_result") for s in steps):
            ac_missing.append("Structured test steps and expected results are missing or incomplete.")
    gates.append(
        _gate(
            "acceptance_criteria_to_case_traceability",
            "Acceptance criteria → test case traceability",
            "PASSED" if not ac_missing else "FAILED",
            blocking=False,
            method="deterministic",
            evidence_references=[f"case:{case.ado_test_case_id if case else 'none'}", f"source:{(case.source or '')[:60] if case else 'none'}"],
            explanation=f"Test case #{case.ado_test_case_id or case.id} has explicit traceability source, objective, and {len(json.loads(case.steps_json or '[]'))} structured steps." if not ac_missing else " ".join(ac_missing),
            evaluated_at=evaluated_at,
        )
    )

    # 9. Test case to automation script traceability
    trace_issues = []
    if not case:
        trace_issues.append("No TestCase to trace against script.")
    else:
        title_tokens = {tok for tok in re.findall(r"[a-z0-9]{3,}", (case.title or "").lower()) if tok not in {"verify", "with", "that", "from", "and", "the", "for"}}
        src_lower = source.lower()
        overlap = [tok for tok in title_tokens if tok in src_lower]
        if title_tokens and len(overlap) / len(title_tokens) < 0.4:
            trace_issues.append("Script does not sufficiently reflect test case title/intent keywords.")
        if "test(" not in source and "test.describe(" not in source:
            trace_issues.append("Playwright test block is missing.")
    gates.append(
        _gate(
            "case_to_script_traceability",
            "Test case → script traceability",
            "PASSED" if not trace_issues else "FAILED",
            blocking=False,
            method="deterministic",
            evidence_references=[f"script:{script.id}", f"case:{case.ado_test_case_id if case else 'none'}"],
            explanation="Script test block and domain keywords align with mapped test case." if not trace_issues else " ".join(trace_issues),
            evaluated_at=evaluated_at,
        )
    )

    # 10. Business assertion relevance and completeness
    meaningful_lines = [
        stmt.strip()
        for stmt in re.split(r"[;\n]+", source)
        if _MEANINGFUL_ASSERTION_RE.search(stmt)
        and not re.search(r"expect\s*\(\s*(?:true|false|1|0)\s*\)\s*\.toBe\s*\(", stmt)
        and "locator('body').toBeVisible" not in stmt
        and 'locator("body").toBeVisible' not in stmt
    ]
    trivial = re.findall(r"expect\s*\(\s*(?:true|false|1|0)\s*\)\s*\.toBe\s*\(", source)
    has_body_only = "locator('body').toBeVisible" in source or 'locator("body").toBeVisible' in source
    if not meaningful_lines or has_body_only or (len(trivial) > 0 and not meaningful_lines):
        assert_status = "FAILED"
        assert_msg = "Script lacks meaningful business assertions (or uses trivial/body-only checks)."
    else:
        assert_status = "PASSED"
        assert_msg = f"Script contains {len(meaningful_lines)} meaningful Playwright business assertion(s)."
    gates.append(
        _gate(
            "business_assertion_completeness",
            "Business assertion completeness",
            assert_status,
            blocking=False,
            method="deterministic",
            evidence_references=[f"assertions:{len(meaningful_lines)}"],
            explanation=assert_msg,
            evaluated_at=evaluated_at,
        )
    )

    # 11. Test data availability, isolation, and cleanup
    data_issues = []
    if "/register" in source and ("Date.now()" not in source and "Math.random()" not in source):
        data_issues.append("Customer registration does not use unique per-run isolation.")
    if "Place Order" in source and "finally" not in source:
        data_issues.append("Order placement lacks finally-block order cleanup.")
    if "/demo/fixtures/order" in source and ("finally" not in source or "request.delete" not in source):
        data_issues.append("Fixture order setup lacks finally-block DELETE cleanup.")
    gates.append(
        _gate(
            "test_data_isolation_and_cleanup",
            "Test data isolation & cleanup",
            "PASSED" if not data_issues else "FAILED",
            blocking=False,
            method="deterministic",
            evidence_references=[f"unique_customer:{'Date.now()' in source}", f"cleanup_finally:{'finally' in source}"],
            explanation="Test data uses isolated per-run customer setup and cleanup where stateful orders are created." if not data_issues else " ".join(data_issues),
            evaluated_at=evaluated_at,
        )
    )

    # 12. Exact-version Chromium execution evidence, freshness, and target applicability
    exec_refs: List[str] = []
    exec_status = "UNVERIFIED"
    exec_msg = "No passing exact-version Chromium execution evidence was found."
    exec_blocking = False
    if version:
        failed_rows = (
            db.query(TestExecutionResult, FailureAnalysis)
            .outerjoin(FailureAnalysis, FailureAnalysis.result_id == TestExecutionResult.id)
            .filter(TestExecutionResult.script_version_id == version.id, TestExecutionResult.status.in_(["Failed", "Timed Out"]))
            .all()
        )
        blocking_failed_runs = sum(1 for _, fa in failed_rows if should_revoke_script_approval(fa.category if fa else None))
        non_script_failures = [fa.category for _, fa in failed_rows if fa is not None and not should_revoke_script_approval(fa.category)]
        if blocking_failed_runs:
            exec_status = "FAILED"
            exec_blocking = True
            exec_msg = f"Exact version has {blocking_failed_runs} unresolved automation/unclassified Failed/Timed Out execution result(s)."
            exec_refs.append(f"failed_results:{blocking_failed_runs}")
        else:
            passed_rows = (
                db.query(TestExecutionResult)
                .filter_by(script_version_id=version.id, status="Passed")
                .order_by(TestExecutionResult.id.desc())
                .all()
            )
            now = _utc_now()
            version_dt = _as_utc(version.created_at)
            fresh_live = None
            stale_reason = None
            for row in passed_rows:
                row_dt = _as_utc(row.created_at)
                if version_dt and row_dt and row_dt < (version_dt - timedelta(seconds=10)):
                    stale_reason = "Recorded execution result predates this script version."
                    continue
                if row_dt and (now - row_dt) > timedelta(hours=EVIDENCE_FRESHNESS_HOURS):
                    stale_reason = f"Recorded execution result is older than {EVIDENCE_FRESHNESS_HOURS} hours."
                    continue
                fresh_live = row
                break
            if fresh_live is not None:
                exec_status = "PASSED"
                note = (
                    f" ({len(non_script_failures)} non-script failure(s) [{', '.join(sorted(set(non_script_failures)))}] excluded from blocking.)"
                    if non_script_failures
                    else ""
                )
                exec_msg = f"Exact version passed live execution run #{fresh_live.execution_run_id} within freshness window.{note}"
                exec_refs.append(f"execution_run:{fresh_live.execution_run_id}")
            else:
                iso_ok, iso_reason, iso_refs, iso_dt = _verified_isolated_evidence_record(db, script, version, target_url, target_env)
                if iso_ok:
                    exec_status = "PASSED"
                    exec_msg = f"Exact version passed hash-verified isolated Chromium execution ({iso_dt.isoformat() if iso_dt else 'verified'})."
                    exec_refs.extend(iso_refs)
                elif iso_reason or stale_reason:
                    exec_status = "UNVERIFIED"
                    exec_msg = iso_reason or stale_reason
                    exec_refs.extend(iso_refs)
    gates.append(
        _gate(
            "exact_version_chromium_execution",
            "Exact-version Chromium execution & freshness",
            exec_status,
            blocking=exec_blocking,
            method="evidence-hash-verification",
            evidence_references=exec_refs or ["none"],
            explanation=exec_msg,
            limitations="Isolated loopback execution evidence is valid for local-demo loopback targets only; remote targets require live target execution." if exec_status == "PASSED" and any("isolated_report:" in r for r in exec_refs) else None,
            evaluated_at=evaluated_at,
        )
    )

    # 13. Semantic LLM evaluation (cached per immutable version_id + content_hash)
    llm_used = 0
    llm_provider_info = None
    token_usage = None
    cache_reused = False
    reevaluation_reason = "initial_evaluation"
    if version:
        any_prior_for_version = (
            db.query(ScriptQualityEvaluation)
            .filter_by(version_id=version.id, content_hash=content_hash)
            .order_by(ScriptQualityEvaluation.id.desc())
            .first()
        )
        if any_prior_for_version is None:
            any_prior_for_script = db.query(ScriptQualityEvaluation).filter_by(script_id=script.id).first()
            reevaluation_reason = "version_changed" if any_prior_for_script else "initial_evaluation"
        else:
            reevaluation_reason = "version_or_evidence_updated"
    if force_llm:
        reevaluation_reason = "forced_reevaluation"

    cached_eval = (
        db.query(ScriptQualityEvaluation)
        .filter_by(version_id=version.id, content_hash=content_hash, policy_version=POLICY_VERSION, llm_used=1)
        .order_by(ScriptQualityEvaluation.id.desc())
        .first()
        if version and not force_llm
        else None
    )
    if cached_eval is not None:
        try:
            cached_gates = json.loads(cached_eval.gates_json or "[]")
            cached_sem = next((g for g in cached_gates if g.get("gate_id") == "semantic_llm_quality_review"), None)
        except (TypeError, ValueError):
            cached_sem = None
        if cached_sem:
            llm_used = 1
            llm_provider_info = cached_eval.llm_provider_info
            cache_reused = True
            reevaluation_reason = "semantic_cache_reused"
            if cached_eval.token_usage_json:
                try:
                    token_usage = json.loads(cached_eval.token_usage_json)
                except (TypeError, ValueError):
                    token_usage = None
            gates.append({**cached_sem, "evidence_references": [*cached_sem.get("evidence_references", []), f"cached_eval:{cached_eval.id}"]})
        else:
            cached_eval = None

    if cached_eval is None:
        if use_llm:
            try:
                sem = llm_evaluator(story, case, source) if llm_evaluator else _evaluate_semantic_with_llm(story, case, source, application_context=context)
                llm_used = 1
                llm_provider_info = sem.get("provider_info") or "configured-llm"
                token_usage = sem.get("token_usage")
                sem_ok = bool(sem.get("aligned") and sem.get("assertions_sufficient") and sem.get("test_data_safe"))
                gates.append(
                    _gate(
                        "semantic_llm_quality_review",
                        "Semantic LLM quality review",
                        "PASSED" if sem_ok else "FAILED",
                        blocking=False,
                        method="llm",
                        evidence_references=[f"provider:{llm_provider_info}"],
                        explanation=sem.get("rationale") or ("LLM verified alignment between story/case and script assertions." if sem_ok else "LLM identified semantic alignment or assertion gaps."),
                        limitations="; ".join(sem.get("gaps") or []) or None,
                        evaluated_at=evaluated_at,
                    )
                )
            except Exception as exc:
                gates.append(
                    _gate(
                        "semantic_llm_quality_review",
                        "Semantic LLM quality review",
                        "UNVERIFIED",
                        blocking=False,
                        method="llm (unavailable)",
                        evidence_references=["llm:unavailable"],
                        explanation="Configured LLM semantic review could not be completed; routing to human review.",
                        limitations=str(exc),
                        evaluated_at=evaluated_at,
                    )
                )
        else:
            reevaluation_reason = "deterministic_only"
            gates.append(
                _gate(
                    "semantic_llm_quality_review",
                    "Semantic LLM quality review",
                    "UNVERIFIED",
                    blocking=False,
                    method="llm (not-yet-run)",
                    evidence_references=["llm:pending"],
                    explanation="Semantic LLM evaluation has not been executed for this version yet; run Evaluate All Current Versions or review manually.",
                    limitations="No cached semantic LLM evaluation exists for this immutable version.",
                    evaluated_at=evaluated_at,
                )
            )

    passed_gates = [g for g in gates if g["status"] == "PASSED"]
    failed_gates = [g for g in gates if g["status"] == "FAILED"]
    unverified_gates = [g for g in gates if g["status"] == "UNVERIFIED"]
    blocking_failures = [g for g in failed_gates if g.get("blocking")]

    if blocking_failures:
        outcome = "BLOCKED"
    elif failed_gates or unverified_gates:
        outcome = "HUMAN_REVIEW_REQUIRED"
    else:
        outcome = "ELIGIBLE_FOR_POLICY_APPROVAL"

    human_intervention_reasons = [
        f"{g['name']}: {g['explanation']}" + (f" ({g['limitations']})" if g.get("limitations") else "")
        for g in failed_gates + unverified_gates
    ]
    summary_explanation = (
        f"Outcome: {outcome}. {len(passed_gates)}/{len(gates)} quality gates passed"
        + (f"; {len(failed_gates)} failed" if failed_gates else "")
        + (f"; {len(unverified_gates)} unverified" if unverified_gates else "")
        + ". "
        + ("All deterministic, execution, and semantic gates passed for this exact version." if outcome == "ELIGIBLE_FOR_POLICY_APPROVAL" else " ".join(human_intervention_reasons[:3]))
    )
    duration_ms = max(0, int((time.perf_counter() - started_perf) * 1000))

    if persist and version and db.bind is not None:
        reuse_record = False
        if cache_reused and cached_eval is not None and cached_eval.outcome == outcome:
            try:
                prev_statuses = [(g.get("gate_id"), g.get("status")) for g in json.loads(cached_eval.gates_json or "[]")]
                curr_statuses = [(g.get("gate_id"), g.get("status")) for g in gates]
                reuse_record = prev_statuses == curr_statuses
            except (TypeError, ValueError):
                reuse_record = False
        if not reuse_record:
            record = ScriptQualityEvaluation(
                script_id=script.id,
                version_id=version.id,
                content_hash=content_hash,
                outcome=outcome,
                policy_version=POLICY_VERSION,
                gates_json=json.dumps(gates),
                summary_explanation=summary_explanation,
                llm_used=llm_used,
                llm_provider_info=llm_provider_info,
                duration_ms=duration_ms,
                token_usage_json=json.dumps(token_usage) if token_usage else None,
                reevaluation_reason=reevaluation_reason,
            )
            db.add(record)
            db.flush()

    return {
        "script_id": script.id,
        "version_id": version.id if version else None,
        "version_number": version.version_number if version else None,
        "content_hash": content_hash,
        "policy_version": POLICY_VERSION,
        "outcome": outcome,
        "eligible": outcome == "ELIGIBLE_FOR_POLICY_APPROVAL",
        "evaluated_at": evaluated_at,
        "duration_ms": duration_ms,
        "llm_used": bool(llm_used),
        "llm_provider_info": llm_provider_info,
        "token_usage": token_usage,
        "cache_reused": cache_reused,
        "reevaluation_reason": reevaluation_reason,
        "summary_explanation": summary_explanation,
        "human_intervention_reasons": human_intervention_reasons,
        "counts": {
            "total": len(gates),
            "passed": len(passed_gates),
            "failed": len(failed_gates),
            "unverified": len(unverified_gates),
        },
        "gates": gates,
    }

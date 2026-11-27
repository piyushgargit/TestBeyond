"""Generic, evidence-grounded defect proposal formatting, validation, and ADO payload builder."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from agent.config import settings


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_LOCATOR_RE = re.compile(r"Locator:\s*(.+)")
_SECRET_RE = re.compile(
    r"(?i)(authorization\s*[:=]\s*\S+|bearer\s+[A-Za-z0-9._\-]+|"
    r"(?:api[_-]?key|token|password|secret|pat)\s*[:=]\s*[^\s,;\"']+)"
)
_MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MiB safety cap per file
_ALLOWED_ADO_SEVERITIES = ("1 - Critical", "2 - High", "3 - Medium", "4 - Low")


def strip_ansi(text: Optional[str]) -> str:
    return _ANSI_RE.sub("", text or "").strip()


def redact_secrets(text: Optional[str]) -> str:
    cleaned = strip_ansi(text)
    return _SECRET_RE.sub("[REDACTED]", cleaned)


def sanitize_target_url(raw_url: Optional[str]) -> str:
    value = str(raw_url or "").strip()
    if not value:
        return "Not configured"
    parsed = urlparse(value)
    if parsed.scheme and parsed.hostname:
        port = f":{parsed.port}" if parsed.port else ""
        return f"{parsed.scheme}://{parsed.hostname}{port}"
    return "Configured (non-URL target)"


def normalize_ado_severity(severity: Optional[str]) -> str:
    mapping = {
        "1": "1 - Critical",
        "critical": "1 - Critical",
        "1 - critical": "1 - Critical",
        "2": "2 - High",
        "high": "2 - High",
        "2 - high": "2 - High",
        "3": "3 - Medium",
        "medium": "3 - Medium",
        "3 - medium": "3 - Medium",
        "4": "4 - Low",
        "low": "4 - Low",
        "4 - low": "4 - Low",
    }
    raw = str(severity or "3").strip()
    return mapping.get(raw.lower(), raw or "3 - Medium")


def parse_json_list(raw_json: Optional[str]) -> List[Any]:
    if not raw_json:
        return []
    try:
        parsed = json.loads(raw_json)
        return parsed if isinstance(parsed, list) else []
    except (ValueError, TypeError):
        return []


def format_preconditions(case: Any) -> List[str]:
    items = [redact_secrets(str(x)) for x in parse_json_list(getattr(case, "preconditions_json", None)) if str(x).strip()]
    for entry in parse_json_list(getattr(case, "test_data_json", None)):
        if isinstance(entry, dict):
            name = redact_secrets(str(entry.get("name", "")).strip())
            val = redact_secrets(str(entry.get("value", "")).strip())
            if name and val:
                items.append(f"Test data — {name}: {val}")
    return items


def format_reproduction_steps(reproduction_text: Optional[str], case: Any) -> List[str]:
    raw = str(reproduction_text or "").strip()
    lines = [re.sub(r"^\s*\d+\.\s*", "", redact_secrets(line)) for line in raw.splitlines() if line.strip()]
    if lines:
        return lines
    steps = []
    for entry in parse_json_list(getattr(case, "steps_json", None)):
        if isinstance(entry, dict):
            action = redact_secrets(str(entry.get("action", "")).strip())
            expected = redact_secrets(str(entry.get("expected", "")).strip())
            if action and expected:
                steps.append(f"{action} (Expected: {expected})")
            elif action:
                steps.append(action)
    return steps


def extract_assertion_details(error_message: Optional[str], stack_trace: Optional[str] = None) -> Dict[str, Optional[str]]:
    clean_error = redact_secrets(error_message)
    clean_stack = redact_secrets(stack_trace)
    locator_match = _LOCATOR_RE.search(clean_error)
    first_line = next((ln.strip() for ln in clean_error.splitlines() if ln.strip()), None)
    return {
        "clean_error": clean_error or None,
        "clean_stack": clean_stack or None,
        "locator": locator_match.group(1).strip() if locator_match else None,
        "headline": first_line,
    }


def _short_value(val: Optional[str], limit: int = 48) -> str:
    text = redact_secrets(val).strip()
    if len(text) > 1 and ((text[0] == '"' and text[-1] == '"') or (text[0] == "'" and text[-1] == "'")):
        text = text[1:-1]
    return text if len(text) <= limit else text[: limit - 1] + "…"


def generate_defect_title(
    *,
    test_title: Optional[str] = None,
    expected_text: Optional[str] = None,
    actual_text: Optional[str] = None,
    error_message: Optional[str] = None,
    category: Optional[str] = None,
    existing_title: Optional[str] = None,
    user_edited: bool = False,
) -> str:
    """Return a concise, developer-actionable defect title describing the failure."""
    raw_existing = redact_secrets(existing_title).strip()
    raw_test = redact_secrets(test_title).strip()
    if raw_existing and (user_edited or (raw_test and raw_existing.lower() != raw_test.lower())):
        return raw_existing[:255]

    subject = raw_test or raw_existing or "Automated QA check"
    if len(subject) > 95:
        subject = subject[:92].rstrip() + "..."
    exp_short = _short_value(expected_text)
    act_short = _short_value(actual_text)
    assertion = extract_assertion_details(error_message)
    locator_hint = ""
    if assertion["locator"]:
        loc = assertion["locator"]
        tid = re.search(r"getByTestId\(['\"]([^'\"]+)['\"]\)", loc)
        locator_hint = f" on {tid.group(1)}" if tid else ""

    if exp_short and act_short:
        candidate = f"Assertion failure{locator_hint} in '{subject}': expected {exp_short}, got {act_short}"
    elif assertion["headline"]:
        headline = _short_value(assertion["headline"], limit=80)
        cat = redact_secrets(category or "Failure").strip()
        candidate = f"{cat}{locator_hint} in '{subject}': {headline}"
    else:
        cat = redact_secrets(category or "Defect").strip()
        candidate = f"{cat}: failure detected during '{subject}'"
    return candidate[:255]


def generate_business_impact(
    *,
    case: Any = None,
    story: Any = None,
    expected_text: Optional[str] = None,
    actual_text: Optional[str] = None,
    existing_impact: Optional[str] = None,
) -> str:
    raw = redact_secrets(existing_impact).strip()
    if raw and raw.lower() != "not assessed":
        return raw
    story_label = redact_secrets(getattr(story, "title", None) or "").strip()
    case_desc = redact_secrets(getattr(case, "description", None) or "").strip()
    exp_clean = redact_secrets(expected_text).strip()
    act_clean = redact_secrets(actual_text).strip()
    parts: List[str] = []
    if story_label:
        parts.append(f"Impacts requirement '{story_label}'.")
    if case_desc:
        parts.append(case_desc)
    if exp_clean and act_clean:
        parts.append(f"Application behavior diverges from expected acceptance criteria (expected {exp_clean}, observed {act_clean}).")
    if not parts:
        return "Application behavior failed an authorized automated acceptance check and blocks release verification."
    return " ".join(parts)


def collect_defect_evidence_files(result: Any, run: Any) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Gather safe, existing execution artifact files scoped to the run directory."""
    allowed_roots: List[Path] = []
    pw_root: Optional[Path] = None
    try:
        pw_root = settings.get_playwright_dir().resolve()
        allowed_roots.append(pw_root)
    except Exception:
        pass
    resolved_report_dir: Optional[Path] = None
    if run and getattr(run, "report_path", None):
        resolved_report_dir = settings.resolve_relocated_path(run.report_path, root=pw_root) if pw_root else Path(run.report_path).resolve()
        if resolved_report_dir:
            allowed_roots.append(resolved_report_dir)

    def _is_safe_file(candidate: Path) -> bool:
        try:
            resolved = candidate.resolve()
        except OSError:
            return False
        if not resolved.is_file() or resolved.name.lower() == ".env":
            return False
        if resolved.stat().st_size > _MAX_ATTACHMENT_BYTES or resolved.stat().st_size == 0:
            return False
        return any(root == resolved or root in resolved.parents for root in allowed_roots) if allowed_roots else True

    files: List[Dict[str, Any]] = []
    refs: List[str] = []
    seen: set[Path] = set()

    def _add_file(path_value: Optional[str], kind: str, comment: str, preferred_name: Optional[str] = None) -> None:
        if not path_value:
            return
        candidate = (settings.resolve_relocated_path(path_value, root=pw_root) if pw_root else None) or Path(path_value)
        if not _is_safe_file(candidate):
            return
        resolved = candidate.resolve()
        if resolved in seen:
            return
        seen.add(resolved)
        files.append({
            "kind": kind,
            "file_name": preferred_name or resolved.name,
            "path": str(resolved),
            "size_bytes": resolved.stat().st_size,
            "comment": comment,
        })
        refs.append(f"{kind}: {preferred_name or resolved.name}")

    screenshot_path = getattr(result, "screenshot_path", None) if result else None
    trace_path = getattr(result, "trace_path", None) if result else None
    run_prefix = f"run-{getattr(run, 'id', 'x')}-result-{getattr(result, 'id', 'x')}" if run or result else "evidence"

    _add_file(screenshot_path, "Screenshot", "Failure screenshot captured by Playwright.", f"{run_prefix}-{Path(screenshot_path).name}" if screenshot_path else None)
    _add_file(trace_path, "Playwright trace", "Playwright trace archive captured on failure.", f"{run_prefix}-{Path(trace_path).name}" if trace_path else None)

    for artifact_dir_src in (screenshot_path, trace_path):
        if artifact_dir_src:
            resolved_src = (settings.resolve_relocated_path(artifact_dir_src, root=pw_root) if pw_root else None) or Path(artifact_dir_src)
            err_ctx = resolved_src.parent / "error-context.md"
            _add_file(str(err_ctx), "Page snapshot / error context", "DOM & ARIA snapshot at failure.", f"{run_prefix}-error-context.md")

    if run and getattr(run, "report_path", None):
        rpath = resolved_report_dir or Path(run.report_path)
        _add_file(str(rpath / "results.json"), "Playwright JSON report", f"Execution run #{run.id} structured JSON report.", f"run-{run.id}-results.json")
        html_index = rpath / "html-report" / "index.html"
        if _is_safe_file(html_index):
            refs.append(f"Playwright HTML report: run-{run.id}/html-report/index.html")
        run_url_ref = f"/api/dashboard/executions/{run.id}"
        refs.append(f"TestBeyond execution record: {run_url_ref}")

    return files, refs


def _iso_or_none(value: Any) -> Optional[str]:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def compose_defect_report(
    mapping: Any,
    *,
    result: Any = None,
    case: Any = None,
    story: Any = None,
    run: Any = None,
    script_version: Any = None,
    analysis: Any = None,
    user_edited: bool = False,
    target_base_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Build complete structured defect fields, HTML sections, and safe evidence metadata."""
    expected_text = redact_secrets(getattr(mapping, "expected_text", None) or (getattr(result, "expected_result", None) if result else None))
    actual_text = redact_secrets(getattr(mapping, "actual_text", None) or (getattr(result, "actual_result", None) if result else None))
    error_message = getattr(result, "error_message", None) if result else (getattr(analysis, "supporting_evidence", None) if analysis else None)
    stack_trace = getattr(result, "stack_trace", None) if result else None
    category = getattr(analysis, "category", None) if analysis else "Application defect"

    defect_title = generate_defect_title(
        test_title=getattr(result, "test_title", None) or getattr(case, "title", None),
        expected_text=expected_text,
        actual_text=actual_text,
        error_message=error_message,
        category=category,
        existing_title=getattr(mapping, "title", None),
        user_edited=user_edited,
    )

    preconditions = format_preconditions(case)
    steps = format_reproduction_steps(getattr(mapping, "reproduction_steps", None), case)
    assertion = extract_assertion_details(error_message, stack_trace)
    summary_text = redact_secrets(
        getattr(mapping, "proposal_description", None)
        or getattr(case, "description", None)
        or defect_title
    )
    impact_text = generate_business_impact(
        case=case,
        story=story,
        expected_text=expected_text,
        actual_text=actual_text,
        existing_impact=getattr(mapping, "business_impact", None),
    )

    evidence_files, evidence_refs = collect_defect_evidence_files(result, run)
    if result and getattr(result, "id", None) and run and getattr(run, "id", None):
        if getattr(result, "screenshot_path", None):
            evidence_refs.append(f"Dashboard screenshot endpoint: /api/dashboard/executions/{run.id}")

    executed_at = _iso_or_none(
        (getattr(result, "created_at", None) if result else None)
        or (getattr(run, "ended_at", None) if run else None)
        or (getattr(run, "started_at", None) if run else None)
        or getattr(mapping, "created_at", None)
    )
    script_ver_label = (
        f"v{getattr(script_version, 'version_number', '?')} (Version ID {getattr(script_version, 'id', '?')}, sha256 {str(getattr(script_version, 'content_hash', ''))[:12]})"
        if script_version
        else (f"Version ID {getattr(result, 'script_version_id', 'Unavailable')}" if result and getattr(result, "script_version_id", None) else "Unavailable")
    )
    ado_case_id = getattr(result, "ado_test_case_id", None) or (getattr(case, "ado_test_case_id", None) if case else None)
    sys_info = {
        "application": sanitize_target_url(target_base_url if target_base_url is not None else getattr(settings, "TEST_BASE_URL", None)),
        "environment": redact_secrets(getattr(run, "environment", None) or getattr(settings, "TEST_ENVIRONMENT", None) or "Unavailable"),
        "browser": redact_secrets(getattr(run, "browser", None) or "chromium"),
        "execution_run": f"Run #{getattr(run, 'id', getattr(mapping, 'execution_run_id', '?'))}" + (f" ({getattr(run, 'execution_type', '')})" if run and getattr(run, "execution_type", None) else ""),
        "story": f"Story #{getattr(mapping, 'story_id', '?')}" + (f" — {redact_secrets(getattr(story, 'title', ''))}" if story and getattr(story, "title", None) else ""),
        "test_case": f"ADO Case #{ado_case_id} (Local Case #{getattr(mapping, 'test_case_id', '?')})" if ado_case_id else f"Local Case #{getattr(mapping, 'test_case_id', '?')}",
        "script_version": script_ver_label,
        "executed_at": executed_at or "Unavailable",
        "duration_ms": f"{getattr(result, 'duration_ms', None)} ms" if result and getattr(result, "duration_ms", None) is not None else "Unavailable",
    }

    pre_html = (
        "<ul>" + "".join(f"<li>{html.escape(p)}</li>" for p in preconditions) + "</ul>"
        if preconditions
        else "<p>None explicitly recorded on the linked test case.</p>"
    )
    steps_html = (
        "<ol>" + "".join(f"<li>{html.escape(s)}</li>" for s in steps) + "</ol>"
        if steps
        else "<p>No reproduction steps recorded.</p>"
    )
    error_block = assertion["clean_error"] or "No assertion error details captured."
    stack_excerpt = ""
    if assertion["clean_stack"] and assertion["clean_stack"] != assertion["clean_error"]:
        stack_excerpt = f"<br/><b>Stack Trace Excerpt:</b><pre>{html.escape(assertion['clean_stack'][:1500])}</pre>"
    evidence_html = (
        "<ul>" + "".join(f"<li>{html.escape(ref)}</li>" for ref in evidence_refs) + "</ul>"
        if evidence_refs
        else "<p>No captured screenshot, trace, or report artifacts available on disk.</p>"
    )

    repro_steps_html = (
        f"<h3>Defect Summary</h3><p>{html.escape(summary_text)} "
        f"(<b>Category:</b> {html.escape(str(category or 'Application defect'))})</p>"
        f"<h3>Preconditions</h3>{pre_html}"
        f"<h3>Steps to Reproduce</h3>{steps_html}"
        f"<h3>Expected Result</h3><p>{html.escape(expected_text or 'Not captured')}</p>"
        f"<h3>Actual Result</h3><p>{html.escape(actual_text or 'Not captured')}</p>"
        f"<h3>Failed Assertion &amp; Error Details</h3><pre>{html.escape(error_block[:2500])}</pre>{stack_excerpt}"
        f"<h3>Business Impact</h3><p>{html.escape(impact_text)}</p>"
        f"<h3>Execution Evidence &amp; Artifacts</h3>{evidence_html}"
    )

    system_info_html = (
        "<ul>"
        f"<li><b>Application Target:</b> {html.escape(sys_info['application'])}</li>"
        f"<li><b>Environment:</b> {html.escape(sys_info['environment'])}</li>"
        f"<li><b>Browser:</b> {html.escape(sys_info['browser'])}</li>"
        f"<li><b>Execution Run:</b> {html.escape(sys_info['execution_run'])}</li>"
        f"<li><b>User Story:</b> {html.escape(sys_info['story'])}</li>"
        f"<li><b>Test Case:</b> {html.escape(sys_info['test_case'])}</li>"
        f"<li><b>Script Version:</b> {html.escape(sys_info['script_version'])}</li>"
        f"<li><b>Executed At (UTC):</b> {html.escape(sys_info['executed_at'])}</li>"
        f"<li><b>Step/Test Duration:</b> {html.escape(sys_info['duration_ms'])}</li>"
        "</ul>"
    )

    description_html = (
        f"<p><b>Defect Summary:</b> {html.escape(summary_text)}</p>"
        f"<p><b>Expected:</b> {html.escape(expected_text or 'Not captured')}<br/>"
        f"<b>Actual:</b> {html.escape(actual_text or 'Not captured')}</p>"
        f"<p><b>Business Impact:</b> {html.escape(impact_text)}</p>"
        f"<p><b>Execution Reference:</b> {html.escape(sys_info['execution_run'])} · "
        f"{html.escape(sys_info['test_case'])} · {html.escape(sys_info['script_version'])}</p>"
    )

    severity_ado = normalize_ado_severity(getattr(mapping, "severity", None) or "3")
    raw_prio = str(getattr(mapping, "priority", None) or "2").strip()
    priority_int = int(raw_prio) if raw_prio.isdigit() and 1 <= int(raw_prio) <= 4 else 2

    return {
        "title": defect_title,
        "summary": summary_text,
        "preconditions": preconditions,
        "steps": steps,
        "expected": expected_text or "Not captured",
        "actual": actual_text or "Not captured",
        "assertion_error": error_block,
        "assertion_locator": assertion["locator"],
        "business_impact": impact_text,
        "system_info": sys_info,
        "evidence_references": evidence_refs,
        "attachments": evidence_files,
        "repro_steps_html": repro_steps_html,
        "system_info_html": system_info_html,
        "description_html": description_html,
        "severity_ado": severity_ado,
        "priority_int": priority_int,
    }


def validate_bug_payload(
    report: Dict[str, Any],
    *,
    test_case_title: Optional[str] = None,
    require_steps: bool = False,
) -> List[str]:
    """Verify required developer-actionable sections are populated before publishing."""
    errors: List[str] = []
    title = str(report.get("title") or "").strip()
    if len(title) < 8:
        errors.append("Bug title must meaningfully describe the defect (at least 8 characters).")
    if test_case_title and title.lower() == str(test_case_title).strip().lower():
        errors.append("Bug title must describe the defect rather than copying the test case title.")
    repro = str(report.get("repro_steps_html") or "")
    for required_section in (
        "Defect Summary",
        "Preconditions",
        "Steps to Reproduce",
        "Expected Result",
        "Actual Result",
        "Failed Assertion",
        "Business Impact",
    ):
        if required_section not in repro:
            errors.append(f"ReproSteps is missing section: {required_section}.")
    if require_steps and not report.get("steps"):
        errors.append("At least one reproduction step is required.")
    expected = str(report.get("expected") or "").strip()
    actual = str(report.get("actual") or "").strip()
    if not expected or expected == "Not captured":
        errors.append("Expected result is required.")
    if not actual or actual == "Not captured":
        errors.append("Actual result is required.")
    impact = str(report.get("business_impact") or "").strip()
    if not impact or impact.lower() == "not assessed":
        errors.append("Business impact is required.")
    if not str(report.get("system_info_html") or "").strip():
        errors.append("SystemInfo cannot be empty.")
    if report.get("severity_ado") not in _ALLOWED_ADO_SEVERITIES:
        errors.append(f"Unsupported Azure DevOps severity: {report.get('severity_ado')}.")
    return errors


def build_work_item_patch(
    report: Dict[str, Any],
    *,
    base_url: str,
    links: Tuple[Optional[int], ...] = (),
    uploaded_attachments: Optional[List[Dict[str, str]]] = None,
    update_existing: bool = False,
) -> List[Dict[str, Any]]:
    """Construct the JSON-Patch document for creating or updating an Azure DevOps Bug."""
    op_name = "replace" if update_existing else "add"
    patch: List[Dict[str, Any]] = [
        {"op": op_name, "path": "/fields/System.Title", "value": str(report["title"])[:512]},
        {"op": op_name, "path": "/fields/Microsoft.VSTS.TCM.ReproSteps", "value": report["repro_steps_html"]},
        {"op": op_name, "path": "/fields/Microsoft.VSTS.TCM.SystemInfo", "value": report["system_info_html"]},
        {"op": op_name, "path": "/fields/System.Description", "value": report["description_html"]},
        {"op": op_name, "path": "/fields/Microsoft.VSTS.Common.Severity", "value": report["severity_ado"]},
        {"op": op_name, "path": "/fields/Microsoft.VSTS.Common.Priority", "value": int(report["priority_int"])},
    ]
    if not update_existing:
        for item_id in links:
            if item_id:
                patch.append({
                    "op": "add",
                    "path": "/relations/-",
                    "value": {
                        "rel": "System.LinkTypes.Related",
                        "url": f"{base_url}/wit/workItems/{item_id}",
                    },
                })
    for att in uploaded_attachments or ():
        patch.append({
            "op": "add",
            "path": "/relations/-",
            "value": {
                "rel": "AttachedFile",
                "url": att["url"],
                "attributes": {"comment": att.get("comment") or "Execution failure evidence"},
            },
        })
    return patch


def verify_persisted_work_item(
    work_item: Dict[str, Any],
    *,
    expected_report: Dict[str, Any],
    expected_link_ids: Tuple[Optional[int], ...],
    expected_attachment_count: int = 0,
) -> Dict[str, Any]:
    """Inspect persisted Azure DevOps Bug fields and relations after create/update."""
    fields = work_item.get("fields") or {}
    relations = work_item.get("relations") or []
    issues: List[str] = []

    persisted_title = str(fields.get("System.Title") or "").strip()
    if not persisted_title:
        issues.append("Persisted System.Title is empty.")
    elif persisted_title != expected_report.get("title"):
        issues.append("Persisted System.Title does not match submitted defect title.")

    for req_field in (
        "Microsoft.VSTS.TCM.ReproSteps",
        "Microsoft.VSTS.TCM.SystemInfo",
        "System.Description",
        "Microsoft.VSTS.Common.Severity",
        "Microsoft.VSTS.Common.Priority",
    ):
        val = fields.get(req_field)
        if val is None or (isinstance(val, str) and not val.strip()):
            issues.append(f"Persisted field {req_field} is empty.")

    if fields.get("Microsoft.VSTS.Common.Severity") != expected_report.get("severity_ado"):
        issues.append(f"Persisted Severity mismatch: {fields.get('Microsoft.VSTS.Common.Severity')!r}.")

    related_urls = [str(r.get("url") or "") for r in relations if r.get("rel") == "System.LinkTypes.Related"]
    for item_id in expected_link_ids:
        if item_id and not any(url.rstrip("/").endswith(f"/{item_id}") for url in related_urls):
            issues.append(f"Missing Related link to work item #{item_id}.")

    attached = [r for r in relations if r.get("rel") == "AttachedFile"]
    if len(attached) < expected_attachment_count:
        issues.append(f"Expected {expected_attachment_count} attachment(s), persisted {len(attached)}.")

    return {
        "verified": len(issues) == 0,
        "issues": issues,
        "persisted_title": persisted_title,
        "has_repro_steps": bool(str(fields.get("Microsoft.VSTS.TCM.ReproSteps") or "").strip()),
        "has_system_info": bool(str(fields.get("Microsoft.VSTS.TCM.SystemInfo") or "").strip()),
        "has_description": bool(str(fields.get("System.Description") or "").strip()),
        "severity": fields.get("Microsoft.VSTS.Common.Severity"),
        "priority": fields.get("Microsoft.VSTS.Common.Priority"),
        "related_count": len(related_urls),
        "attachment_count": len(attached),
    }

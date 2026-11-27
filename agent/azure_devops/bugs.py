"""Azure DevOps bug creation with local fingerprint de-duplication, attachment uploads, and verification."""
import hashlib
import logging
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional
from urllib.parse import quote
import requests
from sqlalchemy import update
from agent.azure_devops.client import AzureDevOpsClient
from agent.database import (
    BugMapping,
    DefectApprovalAudit,
    ExecutionRun,
    FailureAnalysis,
    ScriptVersion,
    SessionLocal,
    TestCase,
    TestExecutionResult,
    UserStory,
)
from agent.services.defect_builder import (
    build_work_item_patch,
    compose_defect_report,
    normalize_ado_severity,
    validate_bug_payload,
    verify_persisted_work_item,
)

logger = logging.getLogger(__name__)
_publish_state = threading.local()


class BugCreationRejectedError(RuntimeError):
    """Raised when Azure DevOps definitively rejects or fails validation before persistence."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


def _extract_ado_error_detail(response) -> str:
    if response is None:
        return "Azure DevOps rejected the bug creation payload."
    try:
        payload = response.json()
        if isinstance(payload, dict) and payload.get("message"):
            return str(payload["message"])[:400]
    except Exception:
        pass
    text = str(getattr(response, "text", "") or "").strip()
    return text[:400] or f"HTTP {getattr(response, 'status_code', 400)}"


def get_last_publish_verification() -> Optional[Dict[str, Any]]:
    return getattr(_publish_state, "last_verification", None)


def upload_attachment(client: Any, file_path: str, file_name: str) -> str:
    """Upload a binary execution artifact to Azure DevOps Attachments API."""
    payload = Path(file_path).read_bytes()
    resp = client.request(
        "POST",
        f"wit/attachments?fileName={quote(file_name)}&api-version=7.1",
        data=payload,
        content_type="application/octet-stream",
    ).json()
    att_url = resp.get("url")
    if not att_url:
        raise RuntimeError(f"Azure DevOps attachment upload for {file_name} did not return a URL.")
    return str(att_url)


def failure_fingerprint(title: str, category: str, error: str) -> str:
    normalized = " ".join((error or "").lower().split())[:1000]
    return hashlib.sha256(f"{title}|{category}|{normalized}".encode()).hexdigest()


def create_bug(
    title,
    description,
    severity="3",
    priority="2",
    story_id=None,
    test_case_id=None,
    client=None,
    *,
    approved_mapping_id=None,
    verify_persisted: Optional[bool] = None,
):
    """Send exactly one create attempt for a previously human-approved proposal."""
    if type(approved_mapping_id) is not int:
        raise PermissionError("A human-approved defect proposal is required.")
    _publish_state.last_verification = None
    db = SessionLocal()
    try:
        mapping = db.get(BugMapping, approved_mapping_id)
        result = db.get(TestExecutionResult, mapping.result_id) if mapping and mapping.result_id else None
        audit = (
            db.query(DefectApprovalAudit)
            .filter_by(defect_mapping_id=approved_mapping_id, proposal_version=mapping.proposal_version, action="APPROVE")
            .order_by(DefectApprovalAudit.id.desc())
            .first()
            if mapping
            else None
        )
        if (
            not mapping
            or mapping.status != "APPROVED_CREATING"
            or mapping.ado_bug_id is not None
            or not result
            or not mapping.approval_actor
            or not mapping.approval_reason
            or not audit
            or audit.actor != mapping.approval_actor
            or audit.reason != mapping.approval_reason
        ):
            raise PermissionError("The proposal has no current human approval or has already been attempted.")

        case = db.get(TestCase, mapping.test_case_id) if mapping.test_case_id else None
        story = db.get(UserStory, mapping.story_id) if mapping.story_id else None
        run = db.get(ExecutionRun, mapping.execution_run_id) if mapping.execution_run_id else None
        script_version = db.get(ScriptVersion, result.script_version_id) if result.script_version_id else None
        analysis = db.query(FailureAnalysis).filter_by(result_id=result.id).first()
        user_edited = (
            db.query(DefectApprovalAudit)
            .filter_by(defect_mapping_id=mapping.id, action="EDIT")
            .first()
            is not None
        )
        report = compose_defect_report(
            mapping,
            result=result,
            case=case,
            story=story,
            run=run,
            script_version=script_version,
            analysis=analysis,
            user_edited=user_edited,
        )
        validation_errors = validate_bug_payload(
            report,
            test_case_title=getattr(case, "title", None) if case else None,
            require_steps=bool(case or mapping.reproduction_steps),
        )
        if validation_errors:
            raise BugCreationRejectedError(
                "Defect payload validation failed before publishing: " + "; ".join(validation_errors),
                status_code=400,
            )

        links = (mapping.story_id, result.ado_test_case_id)
        claimed = db.execute(
            update(BugMapping)
            .where(
                BugMapping.id == mapping.id,
                BugMapping.status == "APPROVED_CREATING",
                BugMapping.ado_bug_id.is_(None),
                BugMapping.proposal_version == audit.proposal_version,
            )
            .values(status="CREATE_SENT")
            .execution_options(synchronize_session=False)
        )
        if claimed.rowcount != 1:
            raise PermissionError("The proposal was already claimed or changed.")
        db.add(
            DefectApprovalAudit(
                defect_mapping_id=mapping.id,
                proposal_version=mapping.proposal_version,
                action="CREATE_ATTEMPT",
                from_status="APPROVED_CREATING",
                to_status="CREATE_SENT",
                actor=mapping.approval_actor,
                reason="One Azure DevOps create attempt authorized",
            )
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

    client = client or AzureDevOpsClient()
    uploaded_attachments: List[Dict[str, str]] = []
    for att in report.get("attachments", []):
        try:
            att_url = upload_attachment(client, att["path"], att["file_name"])
            uploaded_attachments.append({"url": att_url, "comment": att["comment"]})
        except requests.exceptions.HTTPError as exc:
            resp = getattr(exc, "response", None)
            status_code = getattr(resp, "status_code", None)
            if status_code in {400, 401, 403, 404, 422}:
                detail = _extract_ado_error_detail(resp)
                logger.error("Azure DevOps rejected attachment upload for proposal %s (%s): %s", approved_mapping_id, status_code, detail)
                raise BugCreationRejectedError(
                    f"Azure DevOps rejected attachment upload (HTTP {status_code}): {detail}",
                    status_code=status_code,
                ) from exc
            raise

    patch = build_work_item_patch(
        report,
        base_url=client.base_url,
        links=links,
        uploaded_attachments=uploaded_attachments,
        update_existing=False,
    )
    try:
        created = client.request(
            "POST",
            "wit/workitems/$Bug?api-version=7.1",
            json_data=patch,
            content_type="application/json-patch+json",
        ).json()
    except requests.exceptions.HTTPError as exc:
        resp = getattr(exc, "response", None)
        status_code = getattr(resp, "status_code", None)
        if status_code in {400, 401, 403, 404, 422}:
            detail = _extract_ado_error_detail(resp)
            logger.error("Azure DevOps rejected bug creation for proposal %s (%s): %s", approved_mapping_id, status_code, detail)
            raise BugCreationRejectedError(
                f"Azure DevOps rejected bug creation (HTTP {status_code}): {detail}",
                status_code=status_code,
            ) from exc
        raise

    bug_id = created["id"]
    html_url = (created.get("_links") or {}).get("html", {}).get("href")
    if not html_url and "/_apis" in client.base_url:
        html_url = client.base_url.rsplit("/_apis", 1)[0] + "/_workitems/edit/" + str(bug_id)

    should_verify = isinstance(client, AzureDevOpsClient) if verify_persisted is None else bool(verify_persisted)
    if should_verify:
        try:
            persisted = client.request("GET", f"wit/workitems/{bug_id}?$expand=relations&api-version=7.1").json()
            verification = verify_persisted_work_item(
                persisted,
                expected_report=report,
                expected_link_ids=links,
                expected_attachment_count=len(uploaded_attachments),
            )
            _publish_state.last_verification = verification
            if not verification["verified"]:
                logger.warning("Post-publish verification flagged issues for ADO Bug #%s: %s", bug_id, verification["issues"])
        except Exception as exc:
            logger.warning("Post-publish field verification failed for newly created ADO Bug #%s: %s", bug_id, exc)
            _publish_state.last_verification = {"verified": False, "issues": [f"Post-publish readback failed: {exc}"], "attachment_count": len(uploaded_attachments)}

    return bug_id, html_url or created.get("url", "")

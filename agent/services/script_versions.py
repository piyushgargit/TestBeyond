"""Transactional source snapshots for script identities.

This module does not authorize execution. Callers own the transaction.
"""
import hashlib
from pathlib import Path
from sqlalchemy import update

from agent.config import settings
from agent.database import GeneratedScript, ScriptVersion, ScriptVersionApproval, ScriptVersionValidation, RecoveredScriptSource, AuditLog


def shared_demo_safety_issue(source):
    """Reject known shared-state setup in the configured ShopEase demo."""
    source=(source or '').lower()
    if '/reset-demo' in source:return 'Shared demo reset is not permitted in automation.'
    if 'registered_user@test.com' in source:return 'Shared password-reset account is not permitted in automation.'
    return None


def snapshot_script(db, script: GeneratedScript, content: str, reason: str, *, validation_status=None, validation_evidence=None) -> tuple[ScriptVersion, bool]:
    """Append a source snapshot if content changed, leaving commits to the caller."""
    if script.id is None:
        db.flush()
    # SQLite has no SELECT FOR UPDATE. Acquire its write reservation before
    # reading the last version so concurrent writers serialize the sequence.
    if db.bind.dialect.name == "sqlite":
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script.id)
                   .values(id=GeneratedScript.id).execution_options(synchronize_session=False))
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    latest = (db.query(ScriptVersion).filter_by(script_id=script.id)
              .order_by(ScriptVersion.version_number.desc()).first())
    if latest and latest.content_hash == digest and latest.content == content:
        script.current_version_id = latest.id
        return latest, False
    version = ScriptVersion(script_id=script.id,
                            version_number=(latest.version_number + 1 if latest else 1),
                            content=content, content_hash=digest,
                            generation_reason=reason,
                            validation_status=validation_status or script.validation_status or "PENDING",
                            validation_evidence=validation_evidence if validation_evidence is not None else script.validation_errors)
    db.add(version)
    db.flush()
    script.current_version_id = version.id
    if latest:
        script.approval_status = "MANUAL_REVIEW"
    return version, True


def migrate_baselines(db):
    """Capture existing current sources; never infer old execution versions."""
    count = 0
    for script in db.query(GeneratedScript).filter(GeneratedScript.current_version_id.is_(None)).all():
        # Legacy validation flags are not evidence that these exact bytes were
        # compiled. Preserve the flag on the logical record but require fresh
        # version-specific validation before this baseline can be approved.
        _, created = snapshot_script(db, script, script.script_content,
                                     "migration baseline; prior history unknown",
                                     validation_status="PENDING")
        count += int(created)
    return count


def replace_current_script(db, script_id, content, file_path, validation_status, validation_evidence, reason):
    """Atomically snapshot and replace the current logical script in a caller transaction."""
    if db.bind.dialect.name == "sqlite":
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script_id)
                   .values(id=GeneratedScript.id).execution_options(synchronize_session=False))
    script = db.get(GeneratedScript, script_id, populate_existing=True, with_for_update=True)
    if script is None:
        raise ValueError("Script not found")
    snapshot_script(db, script, script.script_content, "pre-regeneration baseline")
    script.file_path = file_path
    script.script_content = content
    script.validation_status = validation_status
    script.validation_errors = None if validation_status == "VALIDATED" else validation_evidence
    version, created = snapshot_script(db, script, content, reason, validation_evidence=validation_evidence)
    if not created:
        # Revalidation of unchanged bytes is still new evidence. In particular,
        # a failed check must not leave a previously approved version eligible,
        # and a later successful check cannot silently revive that approval.
        db.add(ScriptVersionValidation(version_id=version.id, content_hash=version.content_hash,
                                       status=validation_status, evidence=validation_evidence))
        script.approval_status = "MANUAL_REVIEW"
    return script, version, created


def restore_script_version(db, script_id, version_id, actor, reason, allowed_root):
    """Restore a historical source as a new, unapproved version in caller transaction."""
    if not actor or not reason or not reason.strip():
        raise ValueError("Restoration requires operator identity and reason")
    historical = db.get(ScriptVersion, version_id)
    script = db.get(GeneratedScript, script_id)
    if not script or not historical or historical.script_id != script_id:
        raise ValueError("Version does not belong to script")
    digest = hashlib.sha256(historical.content.encode("utf-8")).hexdigest()
    if digest != historical.content_hash:
        raise ValueError("Historical source hash mismatch")
    root = Path(allowed_root).resolve()
    resolved_script = settings.resolve_relocated_path(script.file_path, root=root) or Path(script.file_path).resolve()
    parent = resolved_script.parent
    if root not in parent.parents and parent != root:
        raise ValueError("Script path outside allowed framework")
    artifact = parent / f"restored-script-{script_id}-{digest}.spec.ts"
    try:
        with artifact.open("x", encoding="utf-8", newline="") as output:
            output.write(historical.content)
    except FileExistsError:
        if artifact.read_text(encoding="utf-8") != historical.content:
            raise ValueError("Existing restoration artifact has unexpected contents")
    script, version, created = replace_current_script(db, script_id, historical.content, str(artifact),
        "PENDING", "Restored source requires fresh validation", f"Restored version {version_id}")
    # Even an unchanged restoration must not inherit authorization.
    script.approval_status = "MANUAL_REVIEW"
    script.validation_status = "PENDING"
    db.add(AuditLog(work_item_id=script.story_id, stage="SCRIPT_RESTORE", status="PENDING",
                    message=f"Operator {actor} restored script {script_id} from version {version_id} to version {version.id}: {reason.strip()}"))
    return script, version, created


def approve_current_version(db, script, version_id, content_hash, actor):
    """Record approval only for the exact validated source the operator reviewed."""
    db.flush()
    # Acquire the same write reservation used by regeneration before checking
    # current-version state, then discard any stale ORM identity-map values.
    if db.bind.dialect.name == "sqlite":
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script.id)
                   .values(id=GeneratedScript.id).execution_options(synchronize_session=False))
    db.refresh(script)
    if not actor or script.current_version_id != version_id or script.approval_status not in ('MANUAL_REVIEW','APPROVED'):
        raise ValueError("The reviewed version is no longer current or actor is missing")
    version = db.get(ScriptVersion, version_id)
    if version and shared_demo_safety_issue(version.content):
        raise ValueError(shared_demo_safety_issue(version.content))
    if (not version or version.script_id != script.id or version.content_hash != content_hash
            or hashlib.sha256(version.content.encode("utf-8")).hexdigest() != content_hash
            or version.content != script.script_content or not _version_validated(db, version)
            or script.validation_status != "VALIDATED"):
        raise ValueError("Current script does not match the validated reviewed version")
    db.add(ScriptVersionApproval(version_id=version.id, content_hash=content_hash,
                                 decision="APPROVED", actor=actor))
    script.approval_status = "APPROVED"
    db.flush()


def authorized_version(db, script, disk_content):
    """Return the current approved snapshot only when every source agrees.

    A legacy APPROVED flag is not evidence of which bytes were approved.
    """
    if script.approval_status != "APPROVED" or script.validation_status != "VALIDATED":
        return None
    version = db.get(ScriptVersion, script.current_version_id) if script.current_version_id else None
    if not version or version.script_id != script.id or not _version_validated(db, version):
        return None
    if shared_demo_safety_issue(version.content):
        return None
    digest = hashlib.sha256(disk_content.encode("utf-8")).hexdigest()
    if version.content_hash != digest or version.content != disk_content or script.script_content != disk_content:
        return None
    approval = (db.query(ScriptVersionApproval).filter_by(version_id=version.id)
                .order_by(ScriptVersionApproval.id.desc()).first())
    return version if approval and approval.decision=='APPROVED' and approval.content_hash==digest else None


def review_current_version(db,script,version_id,content_hash,actor,action,reason):
    """Record a version-bound human rejection, deferral or regeneration request."""
    if action not in ('REJECT','DEFER','REQUEST_REGENERATION') or not actor or not reason or not reason.strip():
        raise ValueError('A supported review action, operator and reason are required')
    db.flush()
    if db.bind.dialect.name=='sqlite':
        db.execute(update(GeneratedScript).where(GeneratedScript.id==script.id).values(id=GeneratedScript.id).execution_options(synchronize_session=False))
    db.refresh(script)
    version=db.get(ScriptVersion,version_id)
    if (not version or version.script_id!=script.id or script.current_version_id!=version_id
            or version.content_hash!=content_hash or version.content!=script.script_content
            or hashlib.sha256(version.content.encode('utf-8')).hexdigest()!=content_hash):
        raise ValueError('The reviewed version is stale or modified')
    script.approval_status='REJECTED' if action=='REJECT' else 'MANUAL_REVIEW'
    db.add(ScriptVersionApproval(version_id=version_id,content_hash=content_hash,decision=action,actor=actor))
    db.add(AuditLog(work_item_id=script.story_id,stage='SCRIPT_REVIEW',status=action,
                    message=f'Operator {actor} reviewed script {script.id}, version {version_id}: {reason.strip()}'))
    db.flush()


def _version_validated(db, version):
    latest = (db.query(ScriptVersionValidation).filter_by(version_id=version.id)
              .order_by(ScriptVersionValidation.id.desc()).first())
    if latest:
        return latest.content_hash == version.content_hash and latest.status == "VALIDATED"
    return version.validation_status == "VALIDATED"


def record_current_validation(db, script, version_id, content_hash, disk_content, valid, evidence):
    """Append validation evidence only when current, stored and disk bytes agree."""
    db.flush()
    if db.bind.dialect.name == "sqlite":
        db.execute(update(GeneratedScript).where(GeneratedScript.id == script.id)
                   .values(id=GeneratedScript.id).execution_options(synchronize_session=False))
    db.refresh(script)
    version = db.get(ScriptVersion, version_id)
    digest = hashlib.sha256(disk_content.encode("utf-8")).hexdigest()
    if (not version or script.current_version_id != version_id or version.script_id != script.id
            or digest != content_hash or digest != version.content_hash
            or disk_content != version.content or disk_content != script.script_content):
        raise ValueError("Validation source is stale or modified")
    status = "VALIDATED" if valid else "FAILED"
    db.add(ScriptVersionValidation(version_id=version_id, content_hash=digest, status=status, evidence=evidence))
    script.validation_status = status
    script.validation_errors = None if valid else evidence
    script.approval_status = "MANUAL_REVIEW"
    db.flush()


def recover_backup_source(db, script_id, story_id, test_case_id, content, provenance):
    """Record a matching backup source without inferring its ordering or approval."""
    script = db.get(GeneratedScript, script_id)
    if not script or script.story_id != story_id or script.test_case_id != test_case_id:
        raise ValueError("Backup identity does not match current logical script")
    if not provenance or not isinstance(content, str):
        raise ValueError("Backup source and provenance are required")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    if content == script.script_content:
        return None
    existing = db.query(RecoveredScriptSource).filter_by(script_id=script_id, content_hash=digest, provenance=provenance).first()
    if existing:
        if existing.content != content:
            raise ValueError("Hash collision in recovered source")
        return existing
    recovered = RecoveredScriptSource(script_id=script_id, content=content, content_hash=digest, provenance=provenance)
    db.add(recovered); db.flush()
    return recovered

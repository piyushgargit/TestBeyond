"""Validate existing ShopEase script versions without approving or executing them."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import update
from agent.database import SessionLocal, GeneratedScript, ScriptVersion, ScriptVersionApproval, ScriptVersionValidation
from agent.services.code_validator import TypeScriptValidator
from agent.services.script_versions import record_current_validation


def main():
    db=SessionLocal()
    try:
        ids=[row.id for row in db.query(GeneratedScript).filter(GeneratedScript.story_id.between(36,41)).order_by(GeneratedScript.id)]
        for script_id in ids:
            script=db.get(GeneratedScript,script_id);version=db.get(ScriptVersion,script.current_version_id) if script else None
            if not version:raise ValueError(f'Script {script_id} has no current version.')
            latest=db.query(ScriptVersionValidation).filter_by(version_id=version.id).order_by(ScriptVersionValidation.id.desc()).first()
            if (latest.status if latest else version.validation_status) == 'VALIDATED':
                print(f'script {script_id}: already validated');db.rollback();continue
            path=Path(script.file_path).resolve();root=(ROOT/'automation'/'tests'/'generated').resolve()
            if root not in path.parents or path.read_text(encoding='utf-8') != version.content:
                raise ValueError(f'Script {script_id} source mismatch.')
            version_id,content_hash=version.id,version.content_hash
            result=TypeScriptValidator.validate_script(str(path))
            db.rollback()
            db.execute(update(GeneratedScript).where(GeneratedScript.id==script_id).values(id=GeneratedScript.id))
            script=db.get(GeneratedScript,script_id,populate_existing=True)
            if not script or script.current_version_id != version_id:
                raise ValueError(f'Script {script_id} changed during validation.')
            approval=db.query(ScriptVersionApproval).filter_by(version_id=version_id).order_by(ScriptVersionApproval.id.desc()).first()
            if script.approval_status=='REJECTED' or (approval and approval.decision=='APPROVED'):
                print(f'script {script_id}: skipped because a human or policy decision exists');db.rollback();continue
            latest=db.query(ScriptVersionValidation).filter_by(version_id=version_id).order_by(ScriptVersionValidation.id.desc()).first()
            previous=latest.evidence if latest else db.get(ScriptVersion,version_id).validation_evidence
            try:evidence=json.loads(previous or '{}')
            except (TypeError,ValueError):evidence={'previous_evidence':previous}
            if not isinstance(evidence,dict):evidence={'previous_evidence':previous}
            evidence.update({'checks':result.get('evidence'), 'errors':result.get('errors')})
            record_current_validation(db,script,version_id,content_hash,path.read_text(encoding='utf-8'),
                                      bool(result.get('valid')),json.dumps(evidence))
            db.commit()
            print(f"script {script_id}: {'VALIDATED' if result.get('valid') else 'FAILED'}")
    except Exception:
        db.rollback();raise
    finally:db.close()


if __name__=='__main__':main()

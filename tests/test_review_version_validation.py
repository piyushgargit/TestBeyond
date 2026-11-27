import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, UserStory, TestCase as CaseRecord, GeneratedScript, ScriptVersionApproval, ScriptVersionValidation
from agent.services.script_versions import snapshot_script
from scripts import validate_review_versions as validation


def test_validation_preserves_chromium_evidence_and_does_not_override_approval(tmp_path, monkeypatch):
    root=tmp_path/'automation'/'tests'/'generated';root.mkdir(parents=True)
    file=root/'fixture.spec.ts';file.write_text('fixture source',encoding='utf-8')
    engine=create_engine('sqlite:///'+(tmp_path/'qa.db').as_posix());Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=36,title='Fixture'));db.add(CaseRecord(id=1,story_id=36,title='Fixture',steps_json='[]'))
        script=GeneratedScript(id=1,story_id=36,test_case_id=1,file_path=str(file),script_content='fixture source',approval_status='MANUAL_REVIEW')
        db.add(script);version,_=snapshot_script(db,script,script.script_content,'fixture',validation_status='PENDING')
        db.add(ScriptVersionValidation(version_id=version.id,content_hash=version.content_hash,status='PENDING',evidence=json.dumps({'isolated_chromium':{'result':'passed'}})))
    monkeypatch.setattr(validation,'ROOT',tmp_path);monkeypatch.setattr(validation,'SessionLocal',sessions)
    monkeypatch.setattr(validation.TypeScriptValidator,'validate_script',lambda path:{'valid':True,'evidence':{'structural_checks':'passed','typescript_compilation':'passed'},'errors':None})
    validation.main()
    with sessions.begin() as db:
        script=db.get(GeneratedScript,1);latest=db.query(ScriptVersionValidation).order_by(ScriptVersionValidation.id.desc()).first()
        assert script.approval_status=='MANUAL_REVIEW' and latest.status=='VALIDATED'
        assert json.loads(latest.evidence)['isolated_chromium']['result']=='passed'
        db.add(ScriptVersionApproval(version_id=script.current_version_id,content_hash=latest.content_hash,decision='APPROVED',actor='fixture-human'))
        script.approval_status='APPROVED'
        db.add(ScriptVersionValidation(version_id=script.current_version_id,content_hash=latest.content_hash,status='PENDING',evidence='{}'))
    validation.main()
    with sessions() as db:
        assert db.get(GeneratedScript,1).approval_status=='APPROVED'
        assert db.query(ScriptVersionValidation).count()==3

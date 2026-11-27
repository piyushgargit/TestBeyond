import hashlib
import json
import tempfile
import uuid
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.config import settings
from agent.database import Base, GeneratedScript, TestCase as CaseRecord, UserStory, ExecutionRun, TestExecutionResult as ResultRecord, ScriptVersionApproval
from agent.services import approval_policy, orchestrator, execution
from agent.services.approval_policy import ApprovalEvidence, set_policy, set_version_attestation, ATTESTATION_FIELDS


def test_autonomous_mode_queues_only_evidence_eligible_generated_versions(tmp_path,monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'qa.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine,autoflush=False)
    source="import { test } from '@playwright/test'; test('fixture', async () => {});"
    path=tmp_path/'fixture.spec.ts';path.write_text(source,encoding='utf-8')
    monkeypatch.setattr(settings,'get_playwright_dir',lambda:tmp_path)
    monkeypatch.setattr(orchestrator.FeasibilityAnalyzer,'evaluate',lambda *args:('Automatable','fixture'))
    monkeypatch.setattr(orchestrator.TypeScriptValidator,'validate_script',lambda path:{'valid':True,'errors':None,'evidence':{'structural_checks':'passed','typescript_compilation':'passed'}})
    evidence=ApprovalEvidence(source=source,content_hash=hashlib.sha256(source.encode()).hexdigest(),technical_validation=True,
        application_context_verified=True,acceptance_criteria_mapped=True,meaningful_assertions=True,approved_test_data=True,
        safe_operations=True,execution_evidence=True,unresolved_failures=False,test_base_url='http://127.0.0.1:5001',test_environment='local-demo')
    monkeypatch.setattr(approval_policy,'collect_policy_evidence',lambda db,script:evidence)
    calls=[];monkeypatch.setattr(orchestrator.PlaywrightExecutionService,'queue',lambda self,*args:calls.append(args) or 900)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=1,title='Fixture'))
        db.add(CaseRecord(story_id=1,title='Fixture case',steps_json='[]'))
        set_policy(db,'AUTONOMOUS','fixture-human','isolated test')
    db=sessions()
    worker=orchestrator.WorkflowOrchestrator()
    worker.pw_generator=SimpleNamespace(generate_test_script=lambda *args,**kwargs:{'file_path':str(path),'script_content':source})
    result=worker._generate_automation(db,1,execute_autonomous=True)
    assert result['execution_run_id']==900
    script=db.query(GeneratedScript).one()
    assert script.approval_status=='APPROVED' and calls==[(1,'STORY',[script.id])]
    db.close()


@pytest.mark.parametrize('mode', ['INTELLIGENT', 'AUTONOMOUS'])
def test_policy_uses_real_version_linked_chromium_evidence_in_isolated_database(tmp_path, monkeypatch, mode):
    from pathlib import Path
    from agent.services.script_versions import snapshot_script, approve_current_version, review_current_version
    from agent.services.execution import PlaywrightExecutionService
    engine=create_engine('sqlite:///'+(tmp_path/'policy-real.db').as_posix(),connect_args={'check_same_thread':False})
    Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    root=settings.get_playwright_dir().resolve()
    source="import { test, expect } from '@playwright/test'; test('policy fixture', async ({ page }) => { await page.goto('about:blank'); await expect(page).toHaveURL('about:blank'); });\n"
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',suffix='.spec.ts',prefix='fixture-policy-',dir=root/'tests'/'generated',delete=False) as f:
        f.write(source);path=Path(f.name)
    monkeypatch.setattr(execution,'SessionLocal',sessions)
    monkeypatch.setattr(settings,'TEST_BASE_URL','http://127.0.0.1:5001')
    monkeypatch.setattr(settings,'TEST_ENVIRONMENT','local-demo')
    monkeypatch.setattr(settings,'TRUSTED_TEST_BASE_URLS','')
    monkeypatch.setattr(approval_policy,'load_application_context',lambda:{})
    try:
        from agent.services.code_validator import TypeScriptValidator
        validation=TypeScriptValidator.validate_script(str(path))
        assert validation['valid'], validation.get('errors')
        with sessions.begin() as db:
            db.add(UserStory(work_item_id=777001,title='isolated fixture'))
            case=CaseRecord(story_id=777001,title='fixture case',steps_json='[]');db.add(case);db.flush()
            script=GeneratedScript(story_id=777001,test_case_id=case.id,file_path=str(path),script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
            db.add(script)
            evidence=json.dumps({'checks':validation['evidence']})
            version,_=snapshot_script(db,script,source,'isolated fixture',validation_status='VALIDATED',validation_evidence=evidence)
            approve_current_version(db,script,version.id,version.content_hash,'isolated fixture human')
            first=ExecutionRun(run_key='fixture-'+uuid.uuid4().hex,story_id=777001,execution_type='STORY',status='Queued')
            db.add(first);db.flush();first_id,script_id,version_id,content_hash=first.id,script.id,version.id,version.content_hash
        PlaywrightExecutionService()._run(first_id,[])
        with sessions.begin() as db:
            assert db.get(ExecutionRun,first_id).status=='Passed'
            assert db.query(ResultRecord).filter_by(execution_run_id=first_id,script_version_id=version_id,status='Passed').count()==1
            script=db.get(GeneratedScript,script_id)
            review_current_version(db,script,version_id,content_hash,'isolated fixture human','DEFER','exercise policy in isolated test')
            set_version_attestation(db,script,version_id,content_hash,'isolated fixture human',{k:True for k in ATTESTATION_FIELDS},'verified isolated fixture')
            set_policy(db,mode,'isolated fixture human','isolated policy test')
            result=approval_policy.apply_configured_policy(db,script)
            assert result['decision']=='APPROVED_BY_POLICY'
            assert db.query(ScriptVersionApproval).filter_by(version_id=version_id,actor='policy:'+mode,decision='APPROVED').count()==1
            second=ExecutionRun(run_key='fixture-'+uuid.uuid4().hex,story_id=777001,execution_type='STORY',status='Queued')
            db.add(second);db.flush();second_id=second.id
        PlaywrightExecutionService()._run(second_id,[])
        with sessions() as db:
            assert db.get(ExecutionRun,second_id).status=='Passed'
            assert db.query(ResultRecord).filter_by(execution_run_id=second_id,script_version_id=version_id,status='Passed').count()==1
    finally:
        path.unlink(missing_ok=True)

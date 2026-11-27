from dataclasses import replace
import hashlib
import pytest

from agent.services.approval_policy import ApprovalEvidence, apply_policy, current_policy, evaluate_approval_policy, set_policy


@pytest.fixture
def complete():
    source='fixture source'
    return ApprovalEvidence(source=source,content_hash=hashlib.sha256(source.encode()).hexdigest(),
        technical_validation=True,application_context_verified=True,acceptance_criteria_mapped=True,
        meaningful_assertions=True,approved_test_data=True,safe_operations=True,execution_evidence=True,
        unresolved_failures=False,test_base_url='http://127.0.0.1:5001',test_environment='local-demo')


def test_manual_mode_always_requires_human_approval(complete):
    result=evaluate_approval_policy('manual',complete)
    assert result['decision']=='MANUAL_REVIEW' and result['eligible']


@pytest.mark.parametrize('mode',['INTELLIGENT','AUTONOMOUS'])
def test_policy_eligibility_never_itself_grants_authorization(mode,complete):
    result=evaluate_approval_policy(mode,complete)
    assert result['decision']=='ELIGIBLE_FOR_POLICY_AUTHORIZATION' and result['eligible']


@pytest.mark.parametrize('field', ['technical_validation','application_context_verified','acceptance_criteria_mapped',
    'meaningful_assertions','approved_test_data','safe_operations','execution_evidence'])
def test_each_missing_gate_requires_manual_review(field,complete):
    assert evaluate_approval_policy('INTELLIGENT',replace(complete,**{field:False}))['decision']=='MANUAL_REVIEW'
    assert evaluate_approval_policy('AUTONOMOUS',replace(complete,**{field:'yes'}))['decision']=='MANUAL_REVIEW'


def test_tamper_failures_and_production_are_ineligible(complete):
    for evidence in (replace(complete,source='changed'),replace(complete,unresolved_failures=True),
                     replace(complete,test_environment='production'),replace(complete,test_base_url='https://untrusted.example')):
        assert evaluate_approval_policy('AUTONOMOUS',evidence)['decision']=='MANUAL_REVIEW'
    with pytest.raises(ValueError):evaluate_approval_policy('unknown',complete)


def test_policy_state_and_version_authorization_are_isolated(tmp_path,monkeypatch,complete):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.config import settings
    from agent.database import Base, GeneratedScript, ScriptVersionApproval
    from agent.services.script_versions import snapshot_script
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    path=tmp_path/'fixture.spec.ts';path.write_text(complete.source,encoding='utf-8')
    monkeypatch.setattr(settings,'get_playwright_dir',lambda:tmp_path)
    script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content=complete.source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
    db.add(script);version,_=snapshot_script(db,script,complete.source,'isolated fixture')
    assert current_policy(db)['mode']=='MANUAL'
    assert apply_policy(db,script,complete)['decision']=='MANUAL_REVIEW'
    assert db.query(ScriptVersionApproval).count()==0
    set_policy(db,'INTELLIGENT','fixture-human','explicit test fixture');db.flush()
    result=apply_policy(db,script,complete)
    assert result['decision']=='APPROVED_BY_POLICY'
    assert db.query(ScriptVersionApproval).one().version_id==version.id
    assert script.approval_status=='APPROVED'
    from agent.services.approval_policy import revoke_policy_approval_on_failure
    from agent.services.script_versions import authorized_version
    assert revoke_policy_approval_on_failure(db,version.id)
    assert script.approval_status=='MANUAL_REVIEW' and authorized_version(db,script,complete.source) is None
    db.close()


def test_policy_rejects_modified_disk_source(tmp_path,monkeypatch,complete):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.config import settings
    from agent.database import Base, GeneratedScript, ScriptVersionApproval
    from agent.services.script_versions import snapshot_script
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    path=tmp_path/'fixture.spec.ts';path.write_text('modified',encoding='utf-8')
    monkeypatch.setattr(settings,'get_playwright_dir',lambda:tmp_path)
    script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content=complete.source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
    db.add(script);snapshot_script(db,script,complete.source,'fixture')
    set_policy(db,'AUTONOMOUS','fixture-human','fixture');db.flush()
    assert apply_policy(db,script,complete)['decision']=='MANUAL_REVIEW'
    assert db.query(ScriptVersionApproval).count()==0
    db.close()


def test_configured_policy_derives_evidence_and_requires_all_attestations(tmp_path,monkeypatch,complete):
    import json
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.config import settings
    from agent.database import Base, GeneratedScript, TestExecutionResult as Result
    from agent.services import approval_policy
    from agent.services.script_versions import snapshot_script
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    path=tmp_path/'fixture.spec.ts';path.write_text(complete.source,encoding='utf-8')
    monkeypatch.setattr(settings,'get_playwright_dir',lambda:tmp_path)
    monkeypatch.setattr(settings,'TEST_BASE_URL','http://127.0.0.1:5001')
    monkeypatch.setattr(settings,'TEST_ENVIRONMENT','local-demo')
    script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content=complete.source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
    db.add(script);version,_=snapshot_script(db,script,complete.source,'fixture',validation_evidence=json.dumps({'checks':{'structural_checks':'passed','typescript_compilation':'passed'}}))
    db.add(Result(execution_run_id=1,script_version_id=version.id,status='Passed'));db.flush()
    set_policy(db,'INTELLIGENT','fixture-human','fixture');db.flush()
    monkeypatch.setattr(approval_policy,'load_application_context',lambda:{})
    assert approval_policy.apply_configured_policy(db,script)['decision']=='MANUAL_REVIEW'
    keys=('application_context_verified','acceptance_criteria_mapped','meaningful_assertions','approved_test_data','safe_operations')
    monkeypatch.setattr(approval_policy,'load_application_context',lambda:{'approval_attestations':{version.content_hash:{key:True for key in keys}}})
    assert approval_policy.apply_configured_policy(db,script)['decision']=='APPROVED_BY_POLICY'
    db.close()


def test_isolated_report_evidence_is_bound_to_version_and_hash(tmp_path,monkeypatch):
    import json
    from types import SimpleNamespace
    from agent.services import approval_policy
    monkeypatch.setattr(approval_policy,'BASE_DIR',tmp_path)
    root=tmp_path/'demo_evidence'/'fixture';root.mkdir(parents=True)
    report=root/'results.json'
    report.write_text(json.dumps({'suites':[{'file':'generated/example.spec.ts','specs':[{'ok':True,'tests':[{'results':[{'status':'passed'}]}]}]}]}),encoding='utf-8')
    digest=hashlib.sha256(report.read_bytes()).hexdigest()
    (root/'version-evidence.json').write_text(json.dumps({'report_sha256':digest,'target':'http://127.0.0.1:5002 (isolated demo)','scripts':[{'script_id':7,'version_number':2,'content_sha256':'source-hash','file':'example.spec.ts','result':'passed'}]}),encoding='utf-8')
    script=SimpleNamespace(id=7,file_path=str(tmp_path/'example.spec.ts'))
    version=SimpleNamespace(version_number=2,content_hash='source-hash')
    proof={'result':'passed','report':str(report),'report_sha256':digest,'target':'http://127.0.0.1:5002 (isolated demo)'}
    assert approval_policy._verified_isolated_report(proof,script,version)
    report.write_text('{}',encoding='utf-8')
    assert not approval_policy._verified_isolated_report(proof,script,version)


def test_policy_evaluation_keeps_new_current_version_with_autoflush_disabled(tmp_path,monkeypatch,complete):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.config import settings
    from agent.database import Base, GeneratedScript
    from agent.services.approval_policy import apply_configured_policy
    from agent.services.script_versions import snapshot_script
    engine=create_engine('sqlite:///'+(tmp_path/'fixture.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine,autoflush=False)
    path=tmp_path/'fixture.spec.ts';path.write_text(complete.source,encoding='utf-8')
    monkeypatch.setattr(settings,'get_playwright_dir',lambda:tmp_path)
    with sessions.begin() as db:
        script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content=complete.source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
        db.add(script);version,_=snapshot_script(db,script,complete.source,'fixture');script_id=script.id;version_id=version.id
        assert apply_configured_policy(db,script)['decision']=='MANUAL_REVIEW'
    with sessions() as db:assert db.get(GeneratedScript,script_id).current_version_id==version_id


def test_execution_failure_classification_preserves_app_and_env_approvals_and_revokes_script_defects(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.config import settings
    from agent.database import Base, BugMapping, ExecutionRun, GeneratedScript, ScriptVersionApproval, TestCase, TestExecutionResult, UserStory
    from agent.services.approval_policy import apply_configured_policy, collect_policy_evidence, current_policy, set_policy
    from agent.services.execution import PlaywrightExecutionService
    from agent.services.script_versions import replace_current_script, snapshot_script

    engine = create_engine('sqlite:///' + (tmp_path / 'revocation_policy.db').as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    monkeypatch.setattr(settings, 'get_playwright_dir', lambda: tmp_path)
    monkeypatch.setattr('agent.services.execution.SessionLocal', sessions)

    valid_src = (
        "import { test, expect } from '@playwright/test';\n"
        "test('Check discount amount', async ({ page }) => {\n"
        "  await page.goto('/cart');\n"
        "  await expect(page.getByTestId('discount')).toHaveText('10%');\n"
        "});\n"
    )
    script_file = tmp_path / 'sample.spec.ts'
    script_file.write_text(valid_src, encoding='utf-8')
    art_dir = tmp_path / 'run-1'
    art_dir.mkdir()

    with sessions() as db:
        db.add(UserStory(work_item_id=10, title='Discount'))
        db.add(TestCase(id=1, story_id=10, ado_test_case_id=11, title='Check discount amount', steps_json='[{"action":"Open cart","expected":"10%"}]'))
        script = GeneratedScript(id=1, story_id=10, test_case_id=1, file_path=str(script_file), script_content=valid_src, validation_status='VALIDATED', approval_status='APPROVED', tags_json='[]')
        db.add(script)
        ver, _ = snapshot_script(db, script, valid_src, 'initial', validation_evidence=json.dumps({'checks': {'structural_checks': 'passed', 'typescript_compilation': 'passed'}}))
        db.add(ScriptVersionApproval(version_id=ver.id, content_hash=ver.content_hash, decision='APPROVED', actor='policy:INTELLIGENT'))
        set_policy(db, 'INTELLIGENT', 'qa_reviewer', 'enabled')
        db.commit()

        def make_run(rid):
            run = ExecutionRun(id=rid, run_key=f'rk-{rid}', story_id=10, execution_type='STORY', status='Running', browser='chromium', environment='local-demo')
            db.add(run)
            db.flush()
            return run

        def write_report(rid, payload):
            p = art_dir / f'results-{rid}.json'
            p.write_text(json.dumps(payload), encoding='utf-8')
            return p

        svc = PlaywrightExecutionService()
        # 1. Application defect mismatch must preserve policy approval
        r1 = make_run(1)
        svc._persist_results(
            db, r1, [(script, script_file)],
            write_report(1, {'suites': [{'specs': [{'file': 'sample.spec.ts', 'title': 'Check discount amount', 'tests': [{'results': [{'status': 'failed', 'duration': 50, 'error': {'message': 'Expected: "10%"\nReceived: "5%"'}}]}]}]}]}),
            art_dir, SimpleNamespace(returncode=1), {1: ver.id},
        )
        assert db.get(GeneratedScript, 1).approval_status == 'APPROVED'
        assert collect_policy_evidence(db, db.get(GeneratedScript, 1)).unresolved_failures is False

        # 2. Infrastructure / timeout failure must preserve policy approval
        r2 = make_run(2)
        svc._persist_results(
            db, r2, [(script, script_file)],
            write_report(2, {'suites': [{'specs': [{'file': 'sample.spec.ts', 'title': 'Check discount amount', 'tests': [{'results': [{'status': 'timedOut', 'duration': 30000, 'error': {'message': 'page.goto: net::ERR_CONNECTION_REFUSED (Timeout 30000ms)'}}]}]}]}]}),
            art_dir, SimpleNamespace(returncode=1), {1: ver.id},
        )
        assert db.get(GeneratedScript, 1).approval_status == 'APPROVED'

        # 3. Confirmed automation locator defect must revoke policy approval to MANUAL_REVIEW
        r3 = make_run(3)
        svc._persist_results(
            db, r3, [(script, script_file)],
            write_report(3, {'suites': [{'specs': [{'file': 'sample.spec.ts', 'title': 'Check discount amount', 'tests': [{'results': [{'status': 'failed', 'duration': 100, 'error': {'message': 'expect(locator) failed\nReceived: <element(s) not found>\nTimeout: 5000ms'}}]}]}]}]}),
            art_dir, SimpleNamespace(returncode=1), {1: ver.id},
        )
        assert db.get(GeneratedScript, 1).approval_status == 'MANUAL_REVIEW'
        assert collect_policy_evidence(db, db.get(GeneratedScript, 1)).unresolved_failures is True

        # 4. Modified script version always enters MANUAL_REVIEW and requires new evaluation/approval
        updated_src = valid_src + "// fixed locator\n"
        script_file.write_text(updated_src, encoding='utf-8')
        s_updated, ver2, created = replace_current_script(db, 1, updated_src, str(script_file), 'VALIDATED', '{}', 'updated locator')
        assert created and ver2.id != ver.id
        assert s_updated.approval_status == 'MANUAL_REVIEW'
        assert current_policy(db)['mode'] == 'INTELLIGENT'

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from agent.database import Base, GeneratedScript
from agent.services.script_versions import snapshot_script
from agent.web import dashboard


def test_approval_requires_operator_and_reviewed_version(monkeypatch,tmp_path):
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    db = sessions()
    path=tmp_path/'test.ts';path.write_text('source',encoding='utf-8')
    script = GeneratedScript(story_id=1, test_case_id=1, file_path=str(path), script_content='source', validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
    db.add(script)
    version, _ = snapshot_script(db, script, 'source', 'baseline')
    script_id, version_id, content_hash = script.id, version.id, version.content_hash
    db.commit()
    db.close()
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'get_playwright_dir', lambda: tmp_path)
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'reviewer')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'test-token')
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    payload = {'confirm': True, 'operator_id': 'reviewer', 'version_id': version_id, 'content_hash': content_hash}
    url = f'/api/dashboard/scripts/{script_id}/approve'
    assert client.post(url, json=payload).status_code == 403
    headers = {'X-Script-Approver-Token': 'test-token'}
    assert client.post(url, json={**payload, 'content_hash': 'wrong'}, headers=headers).status_code == 409
    assert client.post(url, json={**payload, 'confirm': False}, headers=headers).status_code == 400
    path.write_text('tampered',encoding='utf-8')
    assert client.post(url, json=payload, headers=headers).status_code == 409
    path.write_text('source',encoding='utf-8')
    assert client.post(url, json=payload, headers=headers).status_code == 200
    db = sessions()
    assert db.get(GeneratedScript, script_id).approval_status == 'APPROVED'
    db.close()


def test_review_center_blocks_shared_reset_even_for_authenticated_reviewer(monkeypatch,tmp_path):
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine);source="await page.request.post('/reset-demo');"
    path=tmp_path/'unsafe.ts';path.write_text(source,encoding='utf-8')
    with sessions.begin() as db:
        script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
        db.add(script);version,_=snapshot_script(db,script,source,'fixture');sid,vid,digest=script.id,version.id,version.content_hash
    monkeypatch.setattr(dashboard,'SessionLocal',sessions);monkeypatch.setattr(dashboard.settings,'get_playwright_dir',lambda:tmp_path)
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_ID','reviewer');monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_TOKEN','test-token')
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    review=client.get('/api/dashboard/script-reviews').json[0]
    assert review['authorization_status']=='BLOCKED' and 'Shared demo reset' in review['coverage_gap']
    response=client.post(f'/api/dashboard/scripts/{sid}/approve',headers={'X-Script-Approver-Token':'test-token'},json={'confirm':True,'operator_id':'reviewer','version_id':vid,'content_hash':digest})
    assert response.status_code==409


def test_review_center_discloses_unique_customer_test_data(monkeypatch,tmp_path):
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine);source='const email = `qa-login-${Date.now()}@shopease.test`;'
    with sessions.begin() as db:
        script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(tmp_path/'source.ts'),script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
        db.add(script);snapshot_script(db,script,source,'fixture')
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp)
    review=app.test_client().get('/api/dashboard/script-reviews').json[0]
    assert 'uniquely created demo customer' in review['fixture_note']


def test_review_feed_does_not_claim_approval_for_changed_disk_source(monkeypatch,tmp_path):
    from agent.services.script_versions import approve_current_version
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine);path=tmp_path/'source.ts';path.write_text('source',encoding='utf-8')
    with sessions.begin() as db:
        script=GeneratedScript(story_id=1,test_case_id=1,file_path=str(path),script_content='source',validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
        db.add(script);version,_=snapshot_script(db,script,'source','fixture');approve_current_version(db,script,version.id,version.content_hash,'fixture-human')
    monkeypatch.setattr(dashboard,'SessionLocal',sessions);monkeypatch.setattr(dashboard.settings,'get_playwright_dir',lambda:tmp_path)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    assert client.get('/api/dashboard/script-reviews').json[0]['authorization_status']=='APPROVED'
    path.write_text('tampered',encoding='utf-8')
    review=client.get('/api/dashboard/script-reviews').json[0]
    assert review['authorization_status']=='BLOCKED' and 'no longer matches' in review['coverage_gap']


def test_validation_records_only_matching_current_source(monkeypatch, tmp_path):
    from agent.database import ScriptVersionValidation
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    source = tmp_path / 'test.spec.ts'
    source.write_text('source', encoding='utf-8')
    db = sessions()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path=str(source), script_content='source', validation_status='PENDING', approval_status='MANUAL_REVIEW')
    db.add(script)
    version, _ = snapshot_script(db, script, 'source', 'restore')
    script_id, version_id, digest = script.id, version.id, version.content_hash
    db.commit(); db.close()
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'reviewer')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'test-token')
    monkeypatch.setattr(dashboard.settings, 'get_playwright_dir', lambda: tmp_path)
    monkeypatch.setattr(dashboard.TypeScriptValidator, 'validate_script', lambda path: {'valid': True, 'status': 'passed', 'errors': None, 'evidence': {'typescript_compilation': 'passed'}})
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    payload = {'operator_id': 'reviewer', 'version_id': version_id, 'content_hash': digest}
    url = f'/api/dashboard/scripts/{script_id}/validate'
    assert client.post(url, json=payload).status_code == 403
    headers = {'X-Script-Approver-Token': 'test-token'}
    assert client.post(url, json={**payload, 'content_hash': 'wrong'}, headers=headers).status_code == 409
    assert client.post(url, json=payload, headers=headers).json['status'] == 'VALIDATED'
    db = sessions()
    validation = db.query(ScriptVersionValidation).one()
    assert 'typescript_compilation' in validation.evidence
    assert db.get(GeneratedScript, script_id).approval_status == 'MANUAL_REVIEW'
    db.close()


def test_version_history_and_diff_are_scoped_to_logical_script(monkeypatch):
    from agent.database import ScriptVersionValidation
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    db = sessions()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path='test.ts', script_content='first\n', validation_status='VALIDATED')
    db.add(script)
    first, _ = snapshot_script(db, script, 'first\n', 'baseline')
    script.script_content = 'second\n'
    second, _ = snapshot_script(db, script, 'second\n', 'regeneration')
    db.add(ScriptVersionValidation(version_id=second.id, content_hash=second.content_hash, status='VALIDATED', evidence='isolated fixture evidence'))
    script_id, left, right = script.id, first.id, second.id
    db.commit(); db.close()
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    versions = client.get(f'/api/dashboard/scripts/{script_id}/versions').json
    assert len(versions) == 2 and versions[0]['current'] and versions[1]['content'] == 'first\n'
    assert versions[0]['validations'][0]['evidence'] == 'isolated fixture evidence'
    assert versions[1]['validations'] == []
    response = client.get(f'/api/dashboard/scripts/{script_id}/versions/compare?left={left}&right={right}')
    assert response.status_code == 200 and '-first' in response.json['diff'] and '+second' in response.json['diff']
    assert client.get(f'/api/dashboard/scripts/{script_id + 1}/versions/compare?left={left}&right={right}').status_code == 404


def test_review_feed_maps_case_to_exact_current_version_without_inheriting_legacy_approval(monkeypatch):
    import json
    from agent.database import TestCase as CaseRecord, UserStory
    from agent.services.script_versions import migrate_baselines
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=42, title='Checkout'))
        case = CaseRecord(story_id=42, ado_test_case_id=79, title='Valid checkout', description='Place an order',
                          steps_json=json.dumps([{'action':'Submit','expected_result':'Order created'}]))
        db.add(case); db.flush()
        db.add(GeneratedScript(story_id=42, test_case_id=case.id, file_path='test.ts', script_content='source',
                               validation_status='VALIDATED', approval_status='APPROVED'))
        db.flush(); migrate_baselines(db)
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    review = app.test_client().get('/api/dashboard/script-reviews').json[0]
    assert review['test_case_id'] == 79 and review['story_id'] == 42
    assert review['source'] == 'source' and review['steps'][0]['expected_result'] == 'Order created'
    assert review['validation_status'] == 'PENDING' and review['authorization_status'] == 'MANUAL_REVIEW'
    case_feed=app.test_client().get('/api/dashboard/test-cases').json
    assert len(case_feed)==1 and case_feed[0]['ado_test_case_id']==79 and case_feed[0]['story_id']==42


def test_bulk_review_is_atomic_and_rejection_revokes_exact_version(tmp_path,monkeypatch):
    from agent.database import ScriptVersionApproval
    from agent.services.script_versions import authorized_version
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    selection=[]
    with sessions.begin() as db:
        for script_id in (1,2):
            path=tmp_path/f'{script_id}.ts';path.write_text(f'source-{script_id}',encoding='utf-8')
            script=GeneratedScript(id=script_id,story_id=1,test_case_id=script_id,file_path=str(path),script_content=f'source-{script_id}',validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
            db.add(script);version,_=snapshot_script(db,script,script.script_content,'fixture')
            selection.append({'id':script_id,'version_id':version.id,'content_hash':version.content_hash})
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    monkeypatch.setattr(dashboard.settings,'get_playwright_dir',lambda:tmp_path)
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_ID','fixture')
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_TOKEN','fixture-token')
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    body={'operator_id':'fixture','confirm':True,'scripts':selection};headers={'X-Script-Approver-Token':'fixture-token'}
    (tmp_path/'2.ts').write_text('tampered',encoding='utf-8')
    assert client.post('/api/dashboard/scripts/approve-reviewed',json=body,headers=headers).status_code==409
    with sessions() as db:assert db.query(ScriptVersionApproval).count()==0
    (tmp_path/'2.ts').write_text('source-2',encoding='utf-8')
    assert client.post('/api/dashboard/scripts/approve-reviewed',json=body,headers=headers).json['count']==2
    review={'operator_id':'fixture','confirm':True,'action':'REJECT','reason':'Needs correction',
            'version_id':selection[0]['version_id'],'content_hash':selection[0]['content_hash']}
    assert client.post('/api/dashboard/scripts/1/review',json={**review,'content_hash':'stale'},headers=headers).status_code==409
    assert client.post('/api/dashboard/scripts/1/review',json=review,headers=headers).json['status']=='REJECTED'
    with sessions() as db:
        script=db.get(GeneratedScript,1)
        assert authorized_version(db,script,'source-1') is None
        # Even a corrupted legacy flag cannot revive an older approval decision.
        script.approval_status='APPROVED';db.flush()
        assert authorized_version(db,script,'source-1') is None


def test_restore_requires_authorized_explicit_review_and_resets_approval(monkeypatch, tmp_path):
    from agent.database import AuditLog
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    db = sessions()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path=str(tmp_path / 'current.spec.ts'), script_content='old', validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
    db.add(script); first, _ = snapshot_script(db, script, 'old', 'baseline')
    script.script_content = 'new'; snapshot_script(db, script, 'new', 'update')
    script_id, version_id = script.id, first.id
    db.commit(); db.close()
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'reviewer')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'test-token')
    monkeypatch.setattr(dashboard.settings, 'get_playwright_dir', lambda: tmp_path)
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    url = f'/api/dashboard/scripts/{script_id}/versions/{version_id}/restore'
    payload = {'operator_id': 'reviewer', 'confirm': True, 'reason': 'review earlier implementation'}
    assert client.post(url, json=payload).status_code == 403
    headers = {'X-Script-Approver-Token': 'test-token'}
    assert client.post(url, json={**payload, 'reason': ''}, headers=headers).status_code == 400
    response = client.post(url, json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json['validation_status'] == 'PENDING' and response.json['approval_status'] == 'MANUAL_REVIEW'
    db = sessions(); assert db.query(AuditLog).filter_by(stage='SCRIPT_RESTORE').count() == 1; db.close()


def test_recovered_sources_are_scoped_and_do_not_claim_execution(monkeypatch):
    from agent.database import RecoveredScriptSource
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    db = sessions()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path='test.ts', script_content='current', validation_status='VALIDATED')
    db.add(script); db.flush()
    db.add(RecoveredScriptSource(script_id=script.id, content='old', content_hash='hash', provenance='backup-digest'))
    script_id = script.id; db.commit(); db.close()
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    result = client.get(f'/api/dashboard/scripts/{script_id}/recovered-sources')
    assert result.status_code == 200 and result.json[0]['execution_association'] == 'unknown'
    assert result.json[0]['provenance'] == 'backup-digest'
    assert client.get(f'/api/dashboard/scripts/{script_id + 1}/recovered-sources').status_code == 404


def test_validation_api_uses_real_project_compiler(monkeypatch, tmp_path):
    import tempfile
    from pathlib import Path
    from agent.database import ScriptVersionValidation
    root = dashboard.settings.get_playwright_dir().resolve()
    source = "import { test } from '@playwright/test';\ntest('compiler fixture', async () => {});\n"
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='validation-fixture-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write(source); path = Path(handle.name)
    try:
        engine = create_engine(f"sqlite:///{tmp_path / 'validation.db'}")
        Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
        db = sessions()
        script = GeneratedScript(story_id=1, test_case_id=1, file_path=str(path), script_content=source, validation_status='PENDING', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, source, 'isolated validation fixture')
        script_id, version_id, digest = script.id, version.id, version.content_hash
        db.commit(); db.close()
        monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
        monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'fixture-reviewer')
        monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'fixture-token')
        app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
        client = app.test_client(); headers = {'X-Script-Approver-Token': 'fixture-token'}
        payload = {'operator_id': 'fixture-reviewer', 'version_id': version_id, 'content_hash': digest}
        response = client.post(f'/api/dashboard/scripts/{script_id}/validate', json=payload, headers=headers)
        assert response.status_code == 200 and response.json['status'] == 'VALIDATED', response.json
        db = sessions(); evidence = db.query(ScriptVersionValidation).one().evidence
        assert 'typescript_compilation' in evidence and 'passed' in evidence; db.close()
        path.write_text(source + '// altered', encoding='utf-8')
        assert client.post(f'/api/dashboard/scripts/{script_id}/validate', json=payload, headers=headers).status_code == 409
    finally:
        path.unlink(missing_ok=True)

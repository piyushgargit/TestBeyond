import hashlib
import json

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, UserStory, TestCase as CaseRecord, GeneratedScript, ScriptVersion, ScriptVersionApproval, ExecutionSetting, AuditLog
from agent.services import approval_policy
from agent.services.approval_policy import ATTESTATION_FIELDS, collect_policy_evidence
from agent.web import dashboard


def test_explicit_version_attestation_is_audited_and_never_approves(tmp_path, monkeypatch):
    engine = create_engine('sqlite:///' + (tmp_path / 'qa.db').as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    source = 'fixture source'
    digest = hashlib.sha256(source.encode()).hexdigest()
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=7, title='Fixture'))
        db.add(CaseRecord(id=8, story_id=7, title='Case', steps_json='[]'))
        db.add(GeneratedScript(id=9, story_id=7, test_case_id=8, file_path='fixture.ts',
                               script_content=source, approval_status='MANUAL_REVIEW', current_version_id=10))
        db.add(ScriptVersion(id=10, script_id=9, version_number=1, content=source, content_hash=digest,
                             generation_reason='fixture', validation_status='PENDING'))
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'fixture-human')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'fixture-secret')
    monkeypatch.setattr(approval_policy, 'load_application_context', lambda: {'approval_attestations': {digest: {k: True for k in ATTESTATION_FIELDS}}})
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    values = {k: True for k in ATTESTATION_FIELDS}
    body = {'operator_id': 'fixture-human', 'confirm': True, 'reason': 'reviewed fixture',
            'version_id': 10, 'content_hash': digest, 'attestations': values}
    headers = {'X-Script-Approver-Token': 'fixture-secret'}
    url = '/api/dashboard/scripts/9/attestation'
    assert client.get(url).json == {'version_id': 10, 'attestations': None}
    assert client.post(url, json=body).status_code == 403
    assert client.post(url, json={**body, 'confirm': False}, headers=headers).status_code == 400
    assert client.post(url, json={**body, 'content_hash': 'stale'}, headers=headers).status_code == 400
    assert client.post(url, json={**body, 'attestations': {}}, headers=headers).status_code == 400
    response = client.post(url, json=body, headers=headers)
    assert response.status_code == 200 and 'no approval' in response.json['message']
    assert client.get(url).json['attestations'] == values
    with sessions() as db:
        assert db.get(GeneratedScript, 9).approval_status == 'MANUAL_REVIEW'
        audit = db.query(AuditLog).filter_by(stage='AUTOMATION_ATTESTATION').one()
        assert json.loads(audit.message)['operator'] == 'fixture-human'
        assert collect_policy_evidence(db, db.get(GeneratedScript, 9)).safe_operations is True
    with sessions.begin() as db:
        db.get(GeneratedScript, 9).approval_status = 'APPROVED'
        db.add(ScriptVersionApproval(version_id=10, content_hash=digest, decision='APPROVED', actor='policy:INTELLIGENT'))
    values['safe_operations'] = False
    assert client.post(url, json=body, headers=headers).status_code == 200
    assert client.get(url).json['attestations']['safe_operations'] is False
    with sessions() as db:
        assert collect_policy_evidence(db, db.get(GeneratedScript, 9)).safe_operations is False
        assert db.get(GeneratedScript, 9).approval_status == 'MANUAL_REVIEW'
        assert db.query(ScriptVersionApproval).order_by(ScriptVersionApproval.id.desc()).first().decision == 'POLICY_REVOKED'
        assert db.query(AuditLog).filter_by(stage='AUTOMATION_ATTESTATION').count() == 2
        assert db.query(ExecutionSetting).count() == 1
    with sessions.begin() as db:
        db.get(GeneratedScript, 9).approval_status = 'APPROVED'
        db.add(ScriptVersionApproval(version_id=10, content_hash=digest, decision='APPROVED', actor='fixture-human'))
    assert client.post(url, json=body, headers=headers).status_code == 200
    with sessions() as db:
        assert db.get(GeneratedScript, 9).approval_status == 'APPROVED'
        assert db.query(ScriptVersionApproval).order_by(ScriptVersionApproval.id.desc()).first().actor == 'fixture-human'

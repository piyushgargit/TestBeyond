from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import AuditLog, Base
from agent.web import dashboard


def test_policy_change_requires_authenticated_explicit_operator_action(tmp_path,monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'policy.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_ID','fixture-human')
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_TOKEN','fixture-token')
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    assert client.get('/api/dashboard/settings/automation-policy').json['mode']=='MANUAL'
    body={'mode':'INTELLIGENT','operator_id':'fixture-human','reason':'fixture only','confirm':True}
    assert client.post('/api/dashboard/settings/automation-policy',json=body).status_code==403
    headers={'X-Script-Approver-Token':'fixture-token'}
    assert client.post('/api/dashboard/settings/automation-policy',json={**body,'confirm':False},headers=headers).status_code==400
    assert client.get('/api/dashboard/settings/automation-policy').json['mode']=='MANUAL'
    assert client.post('/api/dashboard/settings/automation-policy',json=body,headers=headers).json['mode']=='INTELLIGENT'
    with sessions() as db:
        audit=db.query(AuditLog).filter_by(stage='AUTOMATION_POLICY_CHANGE').one()
        assert 'fixture-human' in audit.message and 'fixture only' in audit.message

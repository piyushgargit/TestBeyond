from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, ExecutionRun, GeneratedScript, TestCase as CaseRecord, TestExecutionResult as Result
from agent.web import dashboard


def app_fixture(tmp_path, monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'runs.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add_all([CaseRecord(id=1,story_id=42,ado_test_case_id=79,title='A',steps_json='[]'),
                    CaseRecord(id=2,story_id=42,ado_test_case_id=80,title='B',steps_json='[]')])
        db.add_all([GeneratedScript(id=10,story_id=42,test_case_id=1,file_path='a',script_content='a'),
                    GeneratedScript(id=11,story_id=42,test_case_id=2,file_path='b',script_content='b')])
        db.add_all([ExecutionRun(id=1,run_key='first',story_id=42,execution_type='STORY',status='Failed'),
                    ExecutionRun(id=2,run_key='second',story_id=42,execution_type='STORY',status='Passed')])
        db.add_all([Result(id=101,execution_run_id=1,test_case_id=1,script_version_id=1,status='Failed'),Result(id=102,execution_run_id=1,test_case_id=2,script_version_id=2,status='Passed'),
                    Result(id=201,execution_run_id=2,test_case_id=1,script_version_id=1,status='Passed'),Result(id=202,execution_run_id=2,test_case_id=2,script_version_id=2,status='Failed')])
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_ID','fixture')
    monkeypatch.setattr(dashboard.settings,'SCRIPT_APPROVER_TOKEN','fixture-token')
    calls=[]
    monkeypatch.setattr(dashboard.PlaywrightExecutionService,'queue',lambda self,*args: calls.append(args) or 1234)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp)
    return app.test_client(),calls


def test_rerun_requires_operator_confirmation_and_preserves_result_scope(tmp_path,monkeypatch):
    client,calls=app_fixture(tmp_path,monkeypatch);url='/api/dashboard/executions/1/rerun'
    body={'operator_id':'fixture','confirm':True,'mode':'failed'}
    assert client.post(url,json=body).status_code==403 and calls==[]
    headers={'X-Script-Approver-Token':'fixture-token'}
    assert client.post(url,json={**body,'confirm':False},headers=headers).status_code==400
    assert client.post(url,json=body,headers=headers).status_code==202
    assert calls[-1]==(42,'RERUN',[10])
    assert client.post(url,json={**body,'mode':'selected','result_ids':[201]},headers=headers).status_code==400
    assert client.post(url,json={**body,'mode':'selected','result_ids':[102]},headers=headers).status_code==202
    assert calls[-1]==(42,'RERUN',[11])
    assert client.post(url,json={**body,'mode':'module','story_id':999},headers=headers).status_code==400


def test_comparison_classifies_only_observed_cases(tmp_path,monkeypatch):
    client,_=app_fixture(tmp_path,monkeypatch)
    response=client.get('/api/dashboard/executions/1/compare/2')
    assert response.status_code==200
    assert [item['ado_test_case_id'] for item in response.json['fixed']]==[79]
    assert [item['ado_test_case_id'] for item in response.json['newly_failed']]==[80]
    assert response.json['persistent_failures']==[]


def test_unlinked_historical_results_are_not_used_for_targeted_reruns_or_comparisons(tmp_path,monkeypatch):
    client,calls=app_fixture(tmp_path,monkeypatch)
    with dashboard.SessionLocal.begin() as db:
        db.get(Result,101).script_version_id=None
    headers={'X-Script-Approver-Token':'fixture-token'}
    body={'operator_id':'fixture','confirm':True,'mode':'failed'}
    assert client.post('/api/dashboard/executions/1/rerun',json=body,headers=headers).status_code==409
    assert calls==[]
    result=client.get('/api/dashboard/executions/1/compare/2').json
    assert result['fixed']==[]


def test_comparison_does_not_attribute_changed_script_versions_to_application(tmp_path,monkeypatch):
    client,_=app_fixture(tmp_path,monkeypatch)
    with dashboard.SessionLocal.begin() as db:
        db.get(Result,201).script_version_id=999
    result=client.get('/api/dashboard/executions/1/compare/2').json
    assert result['fixed']==[]
    assert [item['ado_test_case_id'] for item in result['newly_failed']]==[80]
    assert 'exact script version' in result['note']

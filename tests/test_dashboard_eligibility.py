from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, GeneratedScript, ExecutionRun, TestExecutionResult as Result
from agent.services.script_versions import snapshot_script
from agent.services import approval_policy
from agent.web import dashboard


def test_eligibility_is_scoped_read_only_and_counts_blocked_versions(tmp_path,monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'db.sqlite').as_posix());Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        for sid,story,source in [(1,1,'safe'),(2,1,"await page.request.post('/reset-demo');"),(3,2,'outside scope')]:
            path=tmp_path/f'{sid}.ts';path.write_text(source,encoding='utf-8')
            script=GeneratedScript(id=sid,story_id=story,test_case_id=sid,file_path=str(path),script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
            db.add(script);snapshot_script(db,script,source,'fixture',validation_status='VALIDATED')
        db.add(ExecutionRun(id=1,run_key='fixture',execution_type='STORY',status='Failed'))
        db.add_all([Result(execution_run_id=1,status='Passed'),Result(execution_run_id=1,status='Timed Out')])
    monkeypatch.setattr(dashboard,'SessionLocal',sessions);monkeypatch.setattr(dashboard.settings,'get_playwright_dir',lambda:tmp_path)
    monkeypatch.setattr(dashboard,'load_application_context',lambda:{'regression_story_ids':[1]})
    monkeypatch.setattr(approval_policy,'load_application_context',lambda:{})
    monkeypatch.setattr(dashboard.settings,'TEST_BASE_URL','http://127.0.0.1:5002')
    monkeypatch.setattr(dashboard.settings,'TEST_ENVIRONMENT','local-demo')
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    result=client.get('/api/dashboard/settings/automation-policy/eligibility').json
    assert result['counts']=={'current_versions':2,'validated':2,'pending_validation':0,'approved':0,'pending_review':1,'blocked':1,'intelligent_eligible':0}
    assert result['policy']=='MANUAL' and 'neither changes policy' in result['note']
    stats=client.get('/api/dashboard/stats').json
    assert stats['total_scripts_validated']==3 and stats['failed_tests']==1 and stats['pass_percentage']==50
    with sessions() as db:assert all(s.approval_status=='MANUAL_REVIEW' for s in db.query(GeneratedScript))

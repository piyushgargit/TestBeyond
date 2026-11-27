from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, BugMapping, ExecutionRun, FailureAnalysis, GeneratedScript, Notification, ScriptVersion, TestCase as CaseRecord, TestExecutionResult as Result, UserStory
from agent.web import dashboard


def test_only_existing_run_artifacts_are_downloadable(tmp_path, monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'qa.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    root=tmp_path/'automation'; directory=root/'execution-artifacts'/'run-fixture'; directory.mkdir(parents=True)
    (directory/'results.json').write_text('{"actual":true}',encoding='utf-8')
    (directory/'screen.png').write_bytes(b'fixture screenshot')
    outside=tmp_path/'private.txt';outside.write_text('not an artifact',encoding='utf-8')
    with sessions.begin() as db:
        db.add(ExecutionRun(id=1,run_key='fixture',execution_type='STORY',status='Failed',story_id=42,report_path=str(directory)))
        db.add(Result(execution_run_id=1,status='Failed',screenshot_path=str(directory/'screen.png'),trace_path=str(outside)))
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    monkeypatch.setattr(dashboard.settings,'get_playwright_dir',lambda:root)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    details=client.get('/api/dashboard/executions/1').json
    assert details['run']['report_url'] and details['results'][0]['screenshot_url']
    assert details['results'][0]['trace_url'] is None
    download=client.get(details['run']['report_url'])
    assert download.status_code==200 and 'attachment' in download.headers['Content-Disposition']
    assert client.get('/api/dashboard/executions/1/artifacts/../../private.txt').status_code==404
    assert client.get('/api/dashboard/executions/999/artifacts/results.json').status_code==404


def test_execution_details_enriches_run_versions_logs_analysis_and_proposals(tmp_path, monkeypatch):
    engine = create_engine('sqlite:///' + (tmp_path / 'details.db').as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    root = tmp_path / 'automation'
    directory = root / 'execution-artifacts' / 'run-details'
    (directory / 'html-report').mkdir(parents=True)
    (directory / 'results.json').write_text('{"stats":{"expected":1}}', encoding='utf-8')
    (directory / 'html-report' / 'index.html').write_text('<html></html>', encoding='utf-8')
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=43, title='Coupons'))
        case = CaseRecord(story_id=43, ado_test_case_id=83, title='Apply SAVE10', description='Discount applied', steps_json='[{"step_number":1,"action":"Apply","expected_result":"10% discount shown"}]')
        db.add(case); db.flush()
        script = GeneratedScript(story_id=43, test_case_id=case.id, file_path='a.spec.ts', script_content='test()')
        db.add(script); db.flush()
        ver = ScriptVersion(script_id=script.id, version_number=3, content='test()', content_hash='a' * 64, generation_reason='regen', validation_status='VALIDATED')
        db.add(ver); db.flush()
        db.add_all([
            ExecutionRun(id=16, run_key='k16', execution_type='STORY', status='Passed', story_id=43, total_tests=1, passed_tests=1, failed_tests=0, duration_ms=14259, report_path=str(directory)),
            ExecutionRun(id=17, run_key='k17', execution_type='MANUAL', status='Failed', story_id=43, total_tests=1, passed_tests=0, failed_tests=1, duration_ms=900),
            ExecutionRun(id=18, run_key='k18', execution_type='REGRESSION', status='Passed', story_id=None, total_tests=1, passed_tests=1, failed_tests=0, duration_ms=500),
        ])
        r16 = Result(execution_run_id=16, story_id=43, test_case_id=case.id, ado_test_case_id=83, script_version_id=ver.id, test_title='Apply SAVE10', status='Passed', duration_ms=1200)
        r17 = Result(execution_run_id=17, story_id=43, test_case_id=case.id, ado_test_case_id=83, script_version_id=ver.id, test_title='Apply SAVE10', status='Failed', error_message='Wrong total', duration_ms=800)
        db.add_all([r16, r17]); db.flush()
        db.add(FailureAnalysis(result_id=r17.id, category='Application defect', summary='Mismatch', probable_root_cause='Wrong formula', bug_recommended=1))
        db.add(BugMapping(fingerprint='fp-17', story_id=43, test_case_id=case.id, execution_run_id=17, result_id=r17.id, title='SAVE10 mismatch', status='PENDING_APPROVAL'))
        db.add(Notification(event_type='EXECUTION_COMPLETED', severity='success', title='Story execution passed', message='Run 16 passed', execution_run_id=16))
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'get_playwright_dir', lambda: root)
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()

    d16 = client.get('/api/dashboard/executions/16').json
    assert d16['run']['duration_ms'] == 14259 and d16['run']['pass_rate'] == 100.0
    assert d16['run']['html_report_url'] and len(d16['run']['logs']) == 1
    assert d16['results'][0]['script_version_number'] == 3 and d16['results'][0]['expected_summary'] == '10% discount shown'

    d17 = client.get('/api/dashboard/executions/17').json
    assert d17['results'][0]['failure_analysis']['category'] == 'Application defect'
    assert len(d17['defect_proposals']) == 1

    d18 = client.get('/api/dashboard/executions/18').json
    assert d18['run']['execution_type'] == 'REGRESSION' and d18['run']['duration_ms'] == 500
    assert isinstance(d18['summary'].get('modules'), list)

import json
from datetime import datetime
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, ExecutionRun, GeneratedScript, TestCase, TestExecutionResult as ExecutionResult, Notification
from agent.services.execution import PlaywrightExecutionService


def test_explicit_script_ids_cannot_bypass_story_scope(monkeypatch):
    from agent.services import execution
    monkeypatch.setattr(execution, 'load_application_context', lambda: {'regression_story_ids': [1, 2]})
    engine = create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    one = GeneratedScript(story_id=1, test_case_id=1, file_path='one.ts', script_content='one', validation_status='VALIDATED', approval_status='APPROVED')
    two = GeneratedScript(story_id=2, test_case_id=2, file_path='two.ts', script_content='two', validation_status='VALIDATED', approval_status='APPROVED')
    db.add_all([one, two]); db.flush()
    service = PlaywrightExecutionService()
    assert [s.id for s in service._eligible_scripts(db, 1, 'STORY', [one.id, two.id])] == [one.id]
    assert [s.id for s in service._eligible_scripts(db, 1, 'REGRESSION', [one.id, two.id])] == [one.id, two.id]
    monkeypatch.setattr(execution, 'load_application_context', lambda: {'regression_story_ids': [1]})
    assert [s.id for s in service._eligible_scripts(db, 1, 'REGRESSION', [one.id, two.id])] == [one.id]
    monkeypatch.setattr(execution, 'load_application_context', lambda: {})
    assert service._eligible_scripts(db, 1, 'REGRESSION', [one.id, two.id]) == []
    db.close()


def test_runs_are_serialized_for_shared_demo_inventory(monkeypatch):
    import threading
    service=PlaywrightExecutionService();entered=threading.Event();release=threading.Event();second_entered=threading.Event()
    def run_once(run_id, script_ids):
        if run_id==1:
            entered.set();assert release.wait(5)
        else:second_entered.set()
    monkeypatch.setattr(service,'_run_once',run_once)
    first=threading.Thread(target=service._run,args=(1,[]));second=threading.Thread(target=service._run,args=(2,[]))
    first.start();assert entered.wait(5)
    second.start()
    try:assert not second_entered.wait(.2)
    finally:release.set();first.join(5);second.join(5)
    assert second_entered.is_set() and not first.is_alive() and not second.is_alive()


def test_report_results_link_to_selected_versions_and_reject_unknown_files(tmp_path):
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    case = TestCase(story_id=10, ado_test_case_id=100, title='case', steps_json='[]')
    db.add(case); db.flush()
    script = GeneratedScript(story_id=10, test_case_id=case.id, file_path=str(tmp_path / 'original.spec.ts'), script_content='source')
    run = ExecutionRun(run_key='fixture', story_id=10, execution_type='STORY', status='Running', started_at=datetime.utcnow())
    db.add_all([script, run]); db.flush()
    staged = tmp_path / 'qa-agent-run-unique.spec.ts'
    report = tmp_path / 'results.json'
    report.write_text(json.dumps({'suites': [{'specs': [{'file': staged.name, 'title': 'case', 'tests': [{'results': [{'status': 'passed', 'duration': 5}]}]}]}]}), encoding='utf-8')
    service = PlaywrightExecutionService()
    service._persist_results(db, run, [(script, staged)], report, tmp_path, SimpleNamespace(returncode=0), {script.id: 123})
    result = db.query(ExecutionResult).filter_by(execution_run_id=run.id).one()
    assert result.script_version_id == 123
    assert result.test_case_id == case.id and result.ado_test_case_id == 100
    report.write_text(json.dumps({'suites': [{'specs': [{'file': 'unknown.spec.ts', 'title': 'other', 'tests': [{'results': [{'status': 'passed'}]}]}]}]}), encoding='utf-8')
    with pytest.raises(ValueError, match='Cannot uniquely associate'):
        service._persist_results(db, run, [(script, staged)], report, tmp_path, SimpleNamespace(returncode=0), {script.id: 123})
    db.close()


def test_empty_report_is_never_a_passing_run(tmp_path):
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    run = ExecutionRun(run_key='empty-fixture', execution_type='STORY', status='Running', started_at=datetime.utcnow())
    db.add(run); db.flush()
    report = tmp_path / 'empty.json'
    report.write_text(json.dumps({'suites': []}), encoding='utf-8')
    PlaywrightExecutionService()._persist_results(db, run, [], report, tmp_path, SimpleNamespace(returncode=0, stdout='', stderr=''))
    assert run.status == 'Infrastructure Error'
    assert run.total_tests == 0 and 'no test results' in run.error_message
    db.close()


@pytest.mark.parametrize(('playwright_status', 'expected_status', 'failed', 'skipped'), [
    ('skipped', 'Blocked', 0, 1), ('timedOut', 'Failed', 1, 0),
])
def test_skipped_and_timed_out_results_are_not_success(tmp_path, playwright_status, expected_status, failed, skipped):
    engine = create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    case = TestCase(story_id=1, title='fixture', steps_json='[]'); db.add(case); db.flush()
    script = GeneratedScript(story_id=1, test_case_id=case.id, file_path='original.ts', script_content='source')
    run = ExecutionRun(run_key='nonpass-' + playwright_status, story_id=1, execution_type='STORY', status='Running', started_at=datetime.utcnow())
    db.add_all([script, run]); db.flush()
    report = tmp_path / 'results.json'
    report.write_text(json.dumps({'suites': [{'specs': [{'file': 'staged.spec.ts', 'title': 'fixture', 'tests': [{'results': [{'status': playwright_status}]}]}]}]}), encoding='utf-8')
    PlaywrightExecutionService()._persist_results(db, run, [(script, tmp_path / 'staged.spec.ts')], report, tmp_path, SimpleNamespace(returncode=0), {script.id: 1})
    assert (run.status, run.failed_tests, run.skipped_tests) == (expected_status, failed, skipped)
    db.close()


def test_report_attachments_must_exist_within_run_artifacts(tmp_path):
    engine = create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    case = TestCase(story_id=1, title='fixture', steps_json='[]'); db.add(case); db.flush()
    script = GeneratedScript(story_id=1, test_case_id=case.id, file_path='original.ts', script_content='source')
    run = ExecutionRun(run_key='attachments', story_id=1, execution_type='STORY', status='Running', started_at=datetime.utcnow())
    db.add_all([script, run]); db.flush()
    screenshot = tmp_path / 'test-failed.png'; screenshot.write_bytes(b'fixture')
    outside = tmp_path.parent / 'outside-trace.zip'
    report = tmp_path / 'results.json'
    report.write_text(json.dumps({'suites': [{'specs': [{'file': 'staged.spec.ts', 'title': 'fixture', 'tests': [{'results': [{'status': 'passed', 'attachments': [{'name': 'screenshot', 'path': str(screenshot)}, {'name': 'trace', 'path': str(outside)}]}]}]}]}]}), encoding='utf-8')
    PlaywrightExecutionService()._persist_results(db, run, [(script, tmp_path / 'staged.spec.ts')], report, tmp_path, SimpleNamespace(returncode=0), {script.id: 1})
    result = db.query(ExecutionResult).one()
    assert result.screenshot_path == str(screenshot.resolve()) and result.trace_path is None
    db.close()


def test_worker_executes_authorized_snapshot_in_real_chromium(tmp_path, monkeypatch):
    import tempfile
    from agent.config import settings
    from agent.services import execution
    from agent.services.script_versions import snapshot_script, approve_current_version
    engine = create_engine(f"sqlite:///{tmp_path / 'isolated.db'}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    root = settings.get_playwright_dir().resolve()
    source = "import { test, expect } from '@playwright/test';\ntest('isolated snapshot', async ({ page }) => { await page.goto('about:blank'); await expect(page).toHaveURL('about:blank'); });\n"
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='fixture-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write(source)
        path = handle.name
    try:
        db = sessions()
        case = TestCase(story_id=987654, ado_test_case_id=987654, title='isolated', steps_json='[]')
        db.add(case); db.flush()
        script = GeneratedScript(story_id=987654, test_case_id=case.id, file_path=path, script_content=source, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, source, 'isolated test fixture')
        approve_current_version(db, script, version.id, version.content_hash, 'isolated fixture operator')
        run = ExecutionRun(run_key='fixture-' + __import__('uuid').uuid4().hex, story_id=987654, execution_type='STORY', status='Queued')
        db.add(run); db.commit(); run_id, version_id = run.id, version.id; db.close()
        monkeypatch.setattr(execution, 'SessionLocal', sessions)
        monkeypatch.setattr(settings, 'TEST_BASE_URL', 'http://127.0.0.1:5001')
        monkeypatch.setattr(settings, 'TEST_ENVIRONMENT', 'local-demo')
        PlaywrightExecutionService()._run(run_id, [])
        db = sessions(); run = db.get(ExecutionRun, run_id)
        assert run.status == 'Passed', run.error_message
        result = db.query(ExecutionResult).filter_by(execution_run_id=run_id).one()
        assert result.status == 'Passed' and result.script_version_id == version_id
        events = [row.event_type for row in db.query(Notification).filter_by(execution_run_id=run_id).order_by(Notification.id)]
        assert events == ['EXECUTION_STARTED', 'EXECUTION_COMPLETED']
        db.close()
        PlaywrightExecutionService()._run(run_id, [])
        with sessions() as db:
            assert db.query(Notification).filter_by(execution_run_id=run_id,event_type='EXECUTION_STARTED').count() == 1
    finally:
        __import__('pathlib').Path(path).unlink(missing_ok=True)


def test_worker_refuses_modified_disk_source_before_launch(tmp_path, monkeypatch):
    from agent.config import settings
    from agent.services import execution
    from agent.services.script_versions import snapshot_script, approve_current_version
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    source_path = tmp_path / 'fixture.spec.ts'
    source_path.write_text('changed', encoding='utf-8')
    db = sessions()
    case = TestCase(story_id=123, title='fixture', steps_json='[]'); db.add(case); db.flush()
    script = GeneratedScript(story_id=123, test_case_id=case.id, file_path=str(source_path), script_content='approved', validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
    db.add(script); version, _ = snapshot_script(db, script, 'approved', 'fixture')
    approve_current_version(db, script, version.id, version.content_hash, 'fixture operator')
    run = ExecutionRun(run_key='tamper-fixture', story_id=123, execution_type='STORY', status='Queued')
    db.add(run); db.commit(); run_id = run.id; db.close()
    monkeypatch.setattr(execution, 'SessionLocal', sessions)
    monkeypatch.setattr(settings, 'get_playwright_dir', lambda: tmp_path)
    monkeypatch.setattr(settings, 'TEST_BASE_URL', 'http://127.0.0.1:5001')
    monkeypatch.setattr(settings, 'TEST_ENVIRONMENT', 'local-demo')
    def unexpected_launch(*args, **kwargs):
        raise AssertionError('Playwright must not launch for tampered source')
    monkeypatch.setattr(execution.subprocess, 'run', unexpected_launch)
    PlaywrightExecutionService()._run(run_id, [])
    db = sessions()
    assert db.get(ExecutionRun, run_id).status == 'Infrastructure Error'
    assert db.query(ExecutionResult).filter_by(execution_run_id=run_id).count() == 0
    db.close()


def test_worker_rolls_back_partial_results_on_report_error(tmp_path, monkeypatch):
    import tempfile
    from pathlib import Path
    from agent.config import settings
    from agent.services import execution
    from agent.services.script_versions import snapshot_script, approve_current_version
    engine = create_engine(f"sqlite:///{tmp_path / 'partial.db'}")
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    root = settings.get_playwright_dir().resolve()
    source = "import { test } from '@playwright/test'; test('fixture', () => {});\n"
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='fixture-partial-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write(source); path = Path(handle.name)
    try:
        db = sessions(); case = TestCase(story_id=111, title='fixture', steps_json='[]'); db.add(case); db.flush()
        script = GeneratedScript(story_id=111, test_case_id=case.id, file_path=str(path), script_content=source, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, source, 'fixture')
        approve_current_version(db, script, version.id, version.content_hash, 'fixture operator')
        run = ExecutionRun(run_key='partial-' + __import__('uuid').uuid4().hex, story_id=111, execution_type='STORY', status='Queued')
        db.add(run); db.commit(); run_id = run.id; db.close()
        monkeypatch.setattr(execution, 'SessionLocal', sessions)
        monkeypatch.setattr(settings, 'TEST_BASE_URL', 'http://127.0.0.1:5001')
        monkeypatch.setattr(settings, 'TEST_ENVIRONMENT', 'local-demo')
        monkeypatch.setattr(execution.subprocess, 'run', lambda *a, **kw: SimpleNamespace(returncode=0, stdout='', stderr=''))
        def fail_after_result(db, run, *args):
            db.add(ExecutionResult(execution_run_id=run.id, status='Passed'))
            db.flush()
            raise ValueError('simulated malformed report')
        monkeypatch.setattr(PlaywrightExecutionService, '_persist_results', lambda self, *args: fail_after_result(*args))
        PlaywrightExecutionService()._run(run_id, [])
        db = sessions()
        assert db.get(ExecutionRun, run_id).status == 'Infrastructure Error'
        assert db.query(ExecutionResult).filter_by(execution_run_id=run_id).count() == 0
        db.close()
    finally:
        path.unlink(missing_ok=True)


def test_abandoned_staged_files_are_excluded_from_ordinary_discovery():
    import os
    import subprocess
    import tempfile
    from pathlib import Path
    from agent.config import settings
    root = settings.get_playwright_dir().resolve()
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='qa-agent-run-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write("import { test } from '@playwright/test'; test('abandoned fixture', async () => {});\n")
        path = Path(handle.name)
    try:
        env = os.environ.copy(); env.pop('QA_AGENT_STAGED_RUN', None)
        cli = root / 'node_modules' / '.bin' / ('playwright.cmd' if os.name == 'nt' else 'playwright')
        result = subprocess.run([str(cli), 'test', '--list', '--project', 'chromium'], cwd=root, env=env, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stderr
        assert path.name not in result.stdout
    finally:
        path.unlink(missing_ok=True)


def test_generated_versions_are_excluded_from_ordinary_discovery():
    import os
    import subprocess
    import tempfile
    from pathlib import Path
    from agent.config import settings
    root = settings.get_playwright_dir().resolve()
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='story_fixture_', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write("import { test } from '@playwright/test'; test('unapproved generated fixture', async () => {});\n")
        path = Path(handle.name)
    try:
        env = os.environ.copy(); env.pop('QA_AGENT_STAGED_RUN', None)
        cli = root / 'node_modules' / '.bin' / ('playwright.cmd' if os.name == 'nt' else 'playwright')
        ordinary = subprocess.run([str(cli), 'test', '--list', '--project', 'chromium'], cwd=root, env=env, capture_output=True, text=True, timeout=30)
        assert ordinary.returncode == 0, ordinary.stderr
        assert path.name not in ordinary.stdout
        env['QA_AGENT_STAGED_RUN'] = '1'
        selected = subprocess.run([str(cli), 'test', '--list', '--project=chromium', path.as_posix()], cwd=root, env=env, capture_output=True, text=True, timeout=30)
        assert selected.returncode == 0, selected.stderr
        assert path.name in selected.stdout
    finally:
        path.unlink(missing_ok=True)


def test_worker_persists_real_failure_screenshot_and_trace(tmp_path, monkeypatch):
    import tempfile
    from pathlib import Path
    from uuid import uuid4
    from agent.config import settings
    from agent.services import execution
    from agent.services.script_versions import snapshot_script, approve_current_version
    engine = create_engine(f"sqlite:///{tmp_path / 'failure.db'}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    root = settings.get_playwright_dir().resolve()
    source = "import { test, expect } from '@playwright/test';\ntest('isolated controlled failure', async ({ page }) => { await page.goto('about:blank'); await expect(page).toHaveURL('about:blank#expected', { timeout: 1000 }); });\n"
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='fixture-failure-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write(source); path = Path(handle.name)
    try:
        db = sessions(); case = TestCase(story_id=987655, title='isolated failure', steps_json='[]'); db.add(case); db.flush()
        script = GeneratedScript(story_id=987655, test_case_id=case.id, file_path=str(path), script_content=source, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, source, 'isolated controlled fixture')
        approve_current_version(db, script, version.id, version.content_hash, 'isolated fixture operator')
        run = ExecutionRun(run_key='fixture-failure-' + uuid4().hex, story_id=987655, execution_type='STORY', status='Queued')
        db.add(run); db.commit(); run_id = run.id; db.close()
        monkeypatch.setattr(execution, 'SessionLocal', sessions)
        monkeypatch.setattr(settings, 'TEST_BASE_URL', 'http://127.0.0.1:5001')
        monkeypatch.setattr(settings, 'TEST_ENVIRONMENT', 'local-demo')
        PlaywrightExecutionService()._run(run_id, [])
        db = sessions(); run = db.get(ExecutionRun, run_id)
        assert run.status == 'Failed', run.error_message
        result = db.query(ExecutionResult).filter_by(execution_run_id=run_id).one()
        assert result.status == 'Failed' and result.error_message
        assert result.screenshot_path and Path(result.screenshot_path).is_file()
        assert result.trace_path and Path(result.trace_path).is_file()
        db.close()
    finally:
        path.unlink(missing_ok=True)


def test_worker_rejects_staged_source_modified_during_execution(tmp_path, monkeypatch):
    import tempfile
    from pathlib import Path
    from agent.config import settings
    from agent.services import execution
    from agent.services.script_versions import snapshot_script, approve_current_version
    engine = create_engine(f"sqlite:///{tmp_path / 'tamper.db'}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    root = settings.get_playwright_dir().resolve()
    source = "import { test } from '@playwright/test'; test('fixture', () => {});\n"
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.spec.ts', prefix='fixture-tamper-', dir=root / 'tests' / 'generated', delete=False) as handle:
        handle.write(source); path = Path(handle.name)
    try:
        db = sessions(); case = TestCase(story_id=111, title='fixture', steps_json='[]'); db.add(case); db.flush()
        script = GeneratedScript(story_id=111, test_case_id=case.id, file_path=str(path), script_content=source, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, source, 'fixture')
        approve_current_version(db, script, version.id, version.content_hash, 'fixture operator')
        run = ExecutionRun(run_key='tamper-' + __import__('uuid').uuid4().hex, story_id=111, execution_type='STORY', status='Queued')
        db.add(run); db.commit(); run_id = run.id; db.close()
        monkeypatch.setattr(execution, 'SessionLocal', sessions)
        monkeypatch.setattr(settings, 'TEST_BASE_URL', 'http://127.0.0.1:5001')
        monkeypatch.setattr(settings, 'TEST_ENVIRONMENT', 'local-demo')
        def tamper(cmd, **kwargs):
            staged = next(Path(item) for item in cmd if str(item).endswith('.spec.ts'))
            staged.write_text('tampered', encoding='utf-8')
            return SimpleNamespace(returncode=0, stdout='', stderr='')
        monkeypatch.setattr(execution.subprocess, 'run', tamper)
        PlaywrightExecutionService()._run(run_id, [])
        db = sessions(); run = db.get(ExecutionRun, run_id)
        assert run.status == 'Infrastructure Error' and 'changed during execution' in run.error_message
        assert db.query(ExecutionResult).filter_by(execution_run_id=run_id).count() == 0
        db.close()
    finally:
        path.unlink(missing_ok=True)

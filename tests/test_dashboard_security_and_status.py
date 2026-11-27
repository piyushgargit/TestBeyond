"""Security and API verification for dashboard status, execution cancel, webhook auth, and UI JS syntax."""
import hashlib
import re
import subprocess
from pathlib import Path

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from agent.database import Base, BugMapping, ExecutionRun, GeneratedScript, TestCase as CaseRecord, TestExecutionResult as ExecutionResult, UserStory
from agent.services.script_versions import snapshot_script
from agent.web import dashboard, webhook


def test_settings_status_exposes_only_booleans_without_leaking_secrets(monkeypatch):
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'op-id')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'super-secret-script-token')
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_ID', 'def-id')
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_TOKEN', 'super-secret-defect-token')
    monkeypatch.setattr(dashboard.settings, 'QA_AGENT_ENCRYPTION_KEY', 'super-secret-fernet-key')
    monkeypatch.setattr(dashboard.settings, 'WEBHOOK_SECRET', 'super-secret-webhook')
    monkeypatch.setattr(dashboard.settings, 'AZURE_DEVOPS_PAT', 'super-secret-pat')
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    response = app.test_client().get('/api/dashboard/settings/status')
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    for secret in ('super-secret-script-token', 'super-secret-defect-token', 'super-secret-fernet-key', 'super-secret-webhook', 'super-secret-pat'):
        assert secret not in body
    data = response.json
    assert data['script_approver_configured'] is True
    assert data['defect_approver_configured'] is True
    assert data['encryption_key_configured'] is True


def test_cancel_execution_requires_operator_credentials_and_confirmation(tmp_path, monkeypatch):
    engine = create_engine('sqlite:///' + (tmp_path / 'cancel.db').as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(ExecutionRun(id=1, run_key='k1', execution_type='STORY', status='Queued'))
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_ID', 'reviewer')
    monkeypatch.setattr(dashboard.settings, 'SCRIPT_APPROVER_TOKEN', 'secret-token')
    from agent.services import execution
    monkeypatch.setattr(execution, 'SessionLocal', sessions)
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    assert client.post('/api/dashboard/executions/1/cancel', json={'operator_id': 'reviewer', 'confirm': True}).status_code == 403
    assert client.post('/api/dashboard/executions/1/cancel', json={'operator_id': 'reviewer', 'confirm': False}, headers={'X-Script-Approver-Token': 'secret-token'}).status_code == 400
    res = client.post('/api/dashboard/executions/1/cancel', json={'operator_id': 'reviewer', 'confirm': True}, headers={'X-Script-Approver-Token': 'secret-token'})
    assert res.status_code == 200 and res.json['cancelled'] is True


def test_webhook_rejects_empty_configured_secret(monkeypatch):
    monkeypatch.setattr(webhook.settings, 'WEBHOOK_SECRET', '')
    app = Flask(__name__)
    app.register_blueprint(webhook.webhook_bp)
    res = app.test_client().post('/api/webhooks/azure-devops', json={'id': 'evt-empty'})
    assert res.status_code == 401


def test_story_details_and_review_feed_expose_block_and_assertions(tmp_path, monkeypatch):
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    safe_src = "import { test, expect } from '@playwright/test';\ntest('t', async ({page}) => { await expect(page.getByRole('status')).toBeVisible(); });"
    unsafe_src = "await page.request.post('/reset-demo');"
    p1 = tmp_path / 'safe.spec.ts'; p1.write_text(safe_src, encoding='utf-8')
    p2 = tmp_path / 'unsafe.spec.ts'; p2.write_text(unsafe_src, encoding='utf-8')
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=41, title='Cart'))
        c1 = CaseRecord(story_id=41, ado_test_case_id=74, title='Safe case', source='Explicit Acceptance Criteria', steps_json='[]')
        c2 = CaseRecord(story_id=41, ado_test_case_id=75, title='Unsafe case', source='Explicit Acceptance Criteria', steps_json='[]')
        db.add_all([c1, c2]); db.flush()
        c1_id, c2_id = c1.id, c2.id
        s1 = GeneratedScript(story_id=41, test_case_id=c1_id, file_path=str(p1), script_content=safe_src, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        s2 = GeneratedScript(story_id=41, test_case_id=c2_id, file_path=str(p2), script_content=unsafe_src, validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add_all([s1, s2]); db.flush()
        v1, _ = snapshot_script(db, s1, safe_src, 'gen')
        snapshot_script(db, s2, unsafe_src, 'gen')
        res = ExecutionResult(execution_run_id=9, story_id=41, test_case_id=c1_id, script_version_id=v1.id, status='Failed')
        db.add(res); db.flush()
        db.add(BugMapping(fingerprint='fp-x', story_id=41, test_case_id=c1_id, execution_run_id=9, result_id=res.id, status='PENDING_APPROVAL'))
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'get_playwright_dir', lambda: tmp_path)
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()

    details = client.get('/api/dashboard/stories/41/details').json
    by_case = {sc['test_case_id']: sc for sc in details['generated_scripts']}
    assert by_case[c1_id]['is_blocked'] is False
    assert by_case[c2_id]['is_blocked'] is True and by_case[c2_id]['approval_status'] == 'BLOCKED'

    reviews = {r['test_case_id']: r for r in client.get('/api/dashboard/script-reviews').json}
    assert reviews[74]['ac_source'] == 'Explicit Acceptance Criteria'
    assert len(reviews[74]['assertions']) == 1 and 'expect(' in reviews[74]['assertions'][0]
    assert reviews[74]['live_execution']['status'] == 'Failed'
    assert reviews[74]['policy_eligibility']['eligible'] is False

    defect = client.get('/api/dashboard/defects').json[0]
    assert defect['result_id'] is not None


def test_dashboard_inline_javascript_parses_cleanly():
    root = Path(__file__).resolve().parents[1]
    html_text = (root / 'agent' / 'templates' / 'dashboard.html').read_text(encoding='utf-8')
    match = re.search(r'<script>\s*([\s\S]*?)\s*</script>\s*</body>', html_text)
    assert match is not None
    proc = subprocess.run(['node', '-e', 'new Function(require("fs").readFileSync(0,"utf8"))'], input=match.group(1), capture_output=True, text=True, timeout=15)
    assert proc.returncode == 0, proc.stderr

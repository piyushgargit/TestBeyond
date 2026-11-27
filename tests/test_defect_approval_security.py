"""No network calls: live bug creation remains behind explicit human approval."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock
import time

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, BugMapping, DefectApprovalAudit, TestExecutionResult as ExecutionResult
from agent.web import dashboard
from agent.azure_devops import bugs


def setup_fixture(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{(tmp_path / 'defects.db').as_posix()}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        result = ExecutionResult(execution_run_id=1, status='Failed', expected_result='expected', actual_result='actual')
        db.add(result); db.flush()
        db.add(BugMapping(id=1, fingerprint='isolated', result_id=result.id, execution_run_id=1,
                          story_id=42, title='Fixture defect', proposal_version=1, status='PENDING_APPROVAL'))
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_ID', 'fixture-reviewer')
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_TOKEN', 'fixture-token')
    app = Flask(__name__); app.register_blueprint(dashboard.dashboard_bp)
    return app, sessions


def payload():
    return {'operator_id': 'fixture-reviewer', 'confirm': True, 'approval_reason': 'reviewed fixture', 'proposal_version': 1}


def test_bug_creation_requires_secret_confirmation_and_exact_proposal(tmp_path, monkeypatch):
    app, sessions = setup_fixture(tmp_path, monkeypatch)
    calls = []
    monkeypatch.setattr(bugs, 'create_bug', lambda *args, **kwargs: calls.append((args,kwargs)) or (321, 'https://example.invalid/321'))
    client = app.test_client(); url = '/api/dashboard/defects/1/approve'
    assert client.post(url, json=payload()).status_code == 403
    headers = {'X-Defect-Approver-Token': 'fixture-token'}
    assert client.post(url, json={**payload(), 'confirm': False}, headers=headers).status_code == 400
    assert client.post(url, json={**payload(), 'proposal_version': 2}, headers=headers).status_code == 400
    assert not calls
    response = client.post(url, json=payload(), headers=headers)
    assert response.status_code == 200 and response.json['bug_id'] == 321
    assert client.post(url, json=payload(), headers=headers).json['status'] == 'EXISTING'
    assert len(calls) == 1
    with sessions() as db:
        assert db.get(BugMapping, 1).status == 'CREATED'
        assert db.query(DefectApprovalAudit).count() == 2


def test_simultaneous_approvals_invoke_create_once(tmp_path, monkeypatch):
    app, _ = setup_fixture(tmp_path, monkeypatch)
    calls = []; lock = Lock(); barrier = Barrier(2)
    def fake_create(*args, **kwargs):
        with lock:calls.append(args)
        time.sleep(.15)
        return 321, 'https://example.invalid/321'
    monkeypatch.setattr(bugs, 'create_bug', fake_create)
    def submit(_):
        with app.test_client() as client:
            barrier.wait(timeout=5)
            return client.post('/api/dashboard/defects/1/approve', json=payload(), headers={'X-Defect-Approver-Token': 'fixture-token'}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(submit, range(2)))
    assert sorted(statuses) == [200, 409]
    assert len(calls) == 1


def test_uncertain_create_failure_is_not_automatically_retried(tmp_path, monkeypatch):
    app, sessions = setup_fixture(tmp_path, monkeypatch); calls=[]
    def fake_create(*args, **kwargs):
        calls.append(args); raise RuntimeError('fixture transport outcome unknown')
    monkeypatch.setattr(bugs, 'create_bug', fake_create)
    client=app.test_client(); headers={'X-Defect-Approver-Token': 'fixture-token'}
    assert client.post('/api/dashboard/defects/1/approve', json=payload(), headers=headers).status_code == 502
    assert client.post('/api/dashboard/defects/1/approve', json=payload(), headers=headers).status_code == 409
    assert len(calls)==1
    with sessions() as db:assert db.get(BugMapping,1).status=='APPROVED_CREATING'


def test_direct_non_loopback_dashboard_request_is_not_trusted(tmp_path, monkeypatch):
    app, _ = setup_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(dashboard.settings, 'DASHBOARD_ACCESS_TOKEN', '')
    response = app.test_client().get('/api/dashboard/defects', environ_base={'REMOTE_ADDR': '192.0.2.1'})
    assert response.status_code == 403


def test_defect_feed_exposes_only_recorded_execution_evidence(tmp_path, monkeypatch):
    app, _ = setup_fixture(tmp_path, monkeypatch)
    item = app.test_client().get('/api/dashboard/defects').json[0]
    assert item['status'] == 'PENDING_APPROVAL'
    assert item['expected'] == 'expected' and item['actual'] == 'actual'
    assert item['script_version_id'] is None and item['analysis'] is None


def test_low_level_bug_creation_requires_persisted_human_approval_and_claims_once(tmp_path,monkeypatch):
    from unittest.mock import Mock
    app,sessions=setup_fixture(tmp_path,monkeypatch)
    monkeypatch.setattr(bugs,'SessionLocal',sessions)
    client=Mock();client.base_url='https://example.invalid/_apis';client.request.return_value.json.return_value={'id':321,'url':'https://example.invalid/321'}
    import pytest
    with pytest.raises(PermissionError):bugs.create_bug('title','description',client=client)
    with pytest.raises(PermissionError):bugs.create_bug('title','description',client=client,approved_mapping_id=1)
    client.request.assert_not_called()
    with sessions.begin() as db:
        mapping=db.get(BugMapping,1);mapping.status='APPROVED_CREATING';mapping.approval_actor='fixture-reviewer';mapping.approval_reason='reviewed fixture'
        db.add(DefectApprovalAudit(defect_mapping_id=1,proposal_version=1,action='APPROVE',from_status='PENDING_APPROVAL',to_status='APPROVED_CREATING',actor='fixture-reviewer',reason='reviewed fixture'))
    assert bugs.create_bug('ignored','ignored',client=client,approved_mapping_id=1)[0]==321
    with pytest.raises(PermissionError):bugs.create_bug('ignored','ignored',client=client,approved_mapping_id=1)
    assert client.request.call_count==1
    with sessions() as db:
        assert db.get(BugMapping,1).status=='CREATE_SENT'
        assert db.query(DefectApprovalAudit).filter_by(action='CREATE_ATTEMPT').count()==1


def test_edit_creates_a_new_proposal_version_and_stale_approval_is_rejected(tmp_path,monkeypatch):
    app,sessions=setup_fixture(tmp_path,monkeypatch);client=app.test_client()
    body={'operator_id':'fixture-reviewer','confirm':True,'reason':'Clarify impact','proposal_version':1,
          'fields':{'title':'Edited fixture defect','reproduction_steps':'1. Apply SAVE10','business_impact':'Incorrect total','expected_text':'100','actual_text':'50'}}
    assert client.post('/api/dashboard/defects/1/edit',json=body).status_code==403
    headers={'X-Defect-Approver-Token':'fixture-token'}
    response=client.post('/api/dashboard/defects/1/edit',json=body,headers=headers)
    assert response.status_code==200 and response.json['proposal_version']==2
    assert client.post('/api/dashboard/defects/1/edit',json=body,headers=headers).status_code==409
    assert client.post('/api/dashboard/defects/1/approve',json=payload(),headers=headers).status_code==400
    item=client.get('/api/dashboard/defects').json[0]
    assert item['title']=='Edited fixture defect' and item['expected']=='100' and item['actual']=='50'
    assert item['recorded_expected']=='expected' and item['recorded_actual']=='actual'
    history=client.get('/api/dashboard/defects/1/history').json
    assert len(history)==1 and history[0]['action']=='EDIT' and history[0]['proposal_version']==2
    with sessions() as db:
        audit=db.query(DefectApprovalAudit).filter_by(action='EDIT').one()
        assert audit.proposal_version==2 and 'Clarify impact' in audit.reason and 'before' in audit.reason


def test_create_bug_normalizes_numeric_severity_to_ado_allowed_value(tmp_path, monkeypatch):
    from unittest.mock import Mock
    _, sessions = setup_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(bugs, 'SessionLocal', sessions)
    client = Mock()
    client.base_url = 'https://example.invalid/_apis'
    client.request.return_value.json.return_value = {'id': 401, 'url': 'https://example.invalid/401'}
    with sessions.begin() as db:
        mapping = db.get(BugMapping, 1)
        mapping.severity = '3'
        mapping.status = 'APPROVED_CREATING'
        mapping.approval_actor = 'fixture-reviewer'
        mapping.approval_reason = 'reviewed fixture'
        db.add(DefectApprovalAudit(defect_mapping_id=1, proposal_version=1, action='APPROVE', from_status='PENDING_APPROVAL', to_status='APPROVED_CREATING', actor='fixture-reviewer', reason='reviewed fixture'))
    bug_id, _ = bugs.create_bug('ignored', 'ignored', client=client, approved_mapping_id=1)
    assert bug_id == 401
    assert client.request.call_count == 1
    patch = client.request.call_args.kwargs['json_data']
    sev_op = next(op for op in patch if op['path'] == '/fields/Microsoft.VSTS.Common.Severity')
    assert sev_op['value'] == '3 - Medium'


def test_definitive_ado_400_rejection_restores_pending_approval_without_auto_retry(tmp_path, monkeypatch):
    from unittest.mock import Mock
    import requests
    app, sessions = setup_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(bugs, 'SessionLocal', sessions)
    mock_resp = Mock(status_code=400, text='RuleValidationException')
    mock_resp.json.return_value = {'message': "The field 'Severity' contains invalid value"}
    http_err = requests.exceptions.HTTPError('400 Client Error', response=mock_resp)
    client = Mock()
    client.base_url = 'https://example.invalid/_apis'
    client.request.side_effect = http_err
    monkeypatch.setattr(bugs, 'AzureDevOpsClient', lambda: client)
    headers = {'X-Defect-Approver-Token': 'fixture-token'}
    resp = app.test_client().post('/api/dashboard/defects/1/approve', json=payload(), headers=headers)
    assert resp.status_code == 400
    assert resp.json['status'] == 'PENDING_APPROVAL'
    assert 'Severity' in resp.json['error']
    assert client.request.call_count == 1
    with sessions() as db:
        assert db.get(BugMapping, 1).status == 'PENDING_APPROVAL'
        actions = [a.action for a in db.query(DefectApprovalAudit).order_by(DefectApprovalAudit.id).all()]
        assert actions == ['APPROVE', 'CREATE_ATTEMPT', 'CREATE_REJECTED']


def test_reconcile_endpoint_restores_or_links_with_operator_credentials(tmp_path, monkeypatch):
    app, sessions = setup_fixture(tmp_path, monkeypatch)
    with sessions.begin() as db:
        db.get(BugMapping, 1).status = 'CREATE_SENT'
    client = app.test_client()
    headers = {'X-Defect-Approver-Token': 'fixture-token'}
    bad_auth = client.post('/api/dashboard/defects/1/reconcile', json={'operator_id': 'wrong', 'confirm': True, 'proposal_version': 1, 'outcome': 'NOT_CREATED', 'reason': 'checked'}, headers=headers)
    assert bad_auth.status_code == 403
    ok_reset = client.post('/api/dashboard/defects/1/reconcile', json={'operator_id': 'fixture-reviewer', 'confirm': True, 'proposal_version': 1, 'outcome': 'NOT_CREATED', 'reason': 'WIQL Bug count 0'}, headers=headers)
    assert ok_reset.status_code == 200 and ok_reset.json['status'] == 'PENDING_APPROVAL'
    with sessions.begin() as db:
        db.get(BugMapping, 1).status = 'CREATE_SENT'
    ok_link = client.post('/api/dashboard/defects/1/reconcile', json={'operator_id': 'fixture-reviewer', 'confirm': True, 'proposal_version': 1, 'outcome': 'LINK_EXISTING', 'reason': 'Found ADO Bug 555', 'ado_bug_id': 555, 'ado_bug_url': 'https://dev.azure.com/org/proj/_workitems/edit/555'}, headers=headers)
    assert ok_link.status_code == 200 and ok_link.json['status'] == 'CREATED' and ok_link.json['bug_id'] == 555
    with sessions() as db:
        row = db.get(BugMapping, 1)
        assert row.status == 'CREATED' and row.ado_bug_id == 555


def test_generic_defect_builder_repro_steps_system_info_attachments_and_verification(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from agent.database import ExecutionRun, FailureAnalysis, ScriptVersion, TestCase, UserStory
    from agent.services.defect_builder import compose_defect_report, sanitize_target_url, validate_bug_payload

    engine = create_engine(f"sqlite:///{(tmp_path / 'rich_defects.db').as_posix()}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    monkeypatch.setattr(bugs, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard, 'SessionLocal', sessions)
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_ID', 'fixture-reviewer')
    monkeypatch.setattr(dashboard.settings, 'DEFECT_APPROVER_TOKEN', 'fixture-token')
    monkeypatch.setattr('agent.services.defect_builder.settings.TEST_BASE_URL', 'http://user:secret@127.0.0.1:5999/?token=abc')

    run_dir = tmp_path / 'run-abc'
    out_dir = run_dir / 'test-output' / 'tax-check'
    out_dir.mkdir(parents=True)
    png = out_dir / 'test-failed-1.png'
    png.write_bytes(b'\x89PNG\r\n\x1a\nfake')
    trace = out_dir / 'trace.zip'
    trace.write_bytes(b'PK\x03\x04trace')
    ctx = out_dir / 'error-context.md'
    ctx.write_text('# Snapshot\n- tax-amount: $4.00', encoding='utf-8')
    (run_dir / 'results.json').write_text('{"suites":[]}', encoding='utf-8')
    (run_dir / 'html-report').mkdir()
    (run_dir / 'html-report' / 'index.html').write_text('<html></html>', encoding='utf-8')

    with sessions.begin() as db:
        db.add(UserStory(work_item_id=101, title='Regional Tax Calculation'))
        case = TestCase(
            id=11, ado_test_case_id=202, story_id=101,
            title='Verify sales tax calculation at checkout',
            description='Ensure 8% tax rate is calculated cleanly on taxable subtotal.',
            preconditions_json='["Customer shipping address is in taxable region"]',
            test_data_json='[{"name": "Subtotal", "value": "$100.00"}]',
            steps_json='[{"action": "Add taxable item ($100.00) to cart", "expected": "Subtotal $100.00"}, {"action": "Proceed to tax calculation", "expected": "Tax $8.00"}]',
        )
        db.add(case)
        db.add(ScriptVersion(id=55, script_id=9, version_number=2, content='test()', content_hash='deadbeef12345678', generation_reason='fixture', validation_status='VALIDATED'))
        db.add(ExecutionRun(id=77, run_key='run-abc', story_id=101, execution_type='STORY', status='Failed', browser='chromium', environment='local-staging', report_path=str(run_dir)))
        res = ExecutionResult(
            id=88, execution_run_id=77, story_id=101, test_case_id=11, ado_test_case_id=202,
            script_version_id=55, test_title='Verify sales tax calculation at checkout', status='Failed',
            expected_result='"Tax $8.00"', actual_result='"Tax $4.00"',
            error_message='\x1b[31mExpected:\x1b[39m "Tax $8.00"\n\x1b[31mReceived:\x1b[39m "Tax $4.00"\nLocator: getByTestId(\'tax-amount\')',
            screenshot_path=str(png), trace_path=str(trace), duration_ms=2150,
        )
        db.add(res)
        db.add(FailureAnalysis(result_id=88, category='Application defect', summary='Assertion mismatch', supporting_evidence='Mismatch', severity='2', priority='1', bug_recommended=1))
        db.add(BugMapping(
            id=5, fingerprint='tax-fp', story_id=101, test_case_id=11, execution_run_id=77, result_id=88,
            status='APPROVED_CREATING', title='Verify sales tax calculation at checkout', severity='2', priority='1',
            proposal_description=case.description, reproduction_steps='1. Add taxable item ($100.00) to cart\n2. Proceed to tax calculation',
            expected_text='"Tax $8.00"', actual_text='"Tax $4.00"',
            proposal_version=1, approval_actor='fixture-reviewer', approval_reason='Approved tax defect',
        ))
        db.add(DefectApprovalAudit(defect_mapping_id=5, proposal_version=1, action='APPROVE', from_status='PENDING_APPROVAL', to_status='APPROVED_CREATING', actor='fixture-reviewer', reason='Approved tax defect'))

    assert sanitize_target_url('http://user:secret@127.0.0.1:5999/?token=abc') == 'http://127.0.0.1:5999'

    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    feed = app.test_client().get('/api/dashboard/defects').json[0]
    assert feed['publish_ready'] is True
    assert feed['defect_title'] != 'Verify sales tax calculation at checkout'
    assert 'on tax-amount' in feed['defect_title']
    assert 'Customer shipping address is in taxable region' in feed['preconditions']
    assert 'token=' not in feed['ado_preview']['system_info_html'] and 'secret' not in feed['ado_preview']['system_info_html']
    assert len(feed['attachments_preview']) == 4

    uploaded_urls = []
    submitted_patches = []
    def fake_request(method, endpoint, **kwargs):
        resp = Mock()
        if endpoint.startswith('wit/attachments'):
            url = f'https://example.invalid/_apis/wit/attachments/att-{len(uploaded_urls)+1}'
            uploaded_urls.append(endpoint)
            resp.json.return_value = {'id': f'att-{len(uploaded_urls)}', 'url': url}
            return resp
        if endpoint.startswith('wit/workitems/$Bug'):
            patch = kwargs['json_data']
            submitted_patches.append(patch)
            fields = {op['path'].split('/fields/', 1)[1]: op['value'] for op in patch if op['path'].startswith('/fields/')}
            relations = [op['value'] for op in patch if op['path'] == '/relations/-']
            resp.json.return_value = {'id': 901, '_links': {'html': {'href': 'https://example.invalid/_workitems/edit/901'}}, 'fields': fields, 'relations': relations}
            return resp
        if endpoint.startswith('wit/workitems/901'):
            patch = submitted_patches[-1]
            fields = {op['path'].split('/fields/', 1)[1]: op['value'] for op in patch if op['path'].startswith('/fields/')}
            relations = [op['value'] for op in patch if op['path'] == '/relations/-']
            resp.json.return_value = {'id': 901, 'fields': fields, 'relations': relations}
            return resp
        raise AssertionError(f'Unexpected request: {method} {endpoint}')

    mock_client = Mock()
    mock_client.base_url = 'https://example.invalid/_apis'
    mock_client.request.side_effect = fake_request

    bug_id, url = bugs.create_bug('ignored', 'ignored', client=mock_client, approved_mapping_id=5, verify_persisted=True)
    assert bug_id == 901 and url.endswith('/901')
    assert len(uploaded_urls) == 4
    patch_map = {op['path']: op['value'] for op in submitted_patches[0] if op['path'].startswith('/fields/')}
    assert patch_map['/fields/System.Title'] != 'Verify sales tax calculation at checkout'
    assert '<h3>Preconditions</h3>' in patch_map['/fields/Microsoft.VSTS.TCM.ReproSteps']
    assert '<h3>Business Impact</h3>' in patch_map['/fields/Microsoft.VSTS.TCM.ReproSteps']
    assert 'Version ID 55' in patch_map['/fields/Microsoft.VSTS.TCM.SystemInfo']
    assert patch_map['/fields/Microsoft.VSTS.Common.Severity'] == '2 - High'
    assert patch_map['/fields/Microsoft.VSTS.Common.Priority'] == 1
    attached_rels = [op['value'] for op in submitted_patches[0] if op['path'] == '/relations/-' and op['value']['rel'] == 'AttachedFile']
    related_rels = [op['value'] for op in submitted_patches[0] if op['path'] == '/relations/-' and op['value']['rel'] == 'System.LinkTypes.Related']
    assert len(attached_rels) == 4
    assert len(related_rels) == 2
    verification = bugs.get_last_publish_verification()
    assert verification and verification['verified'] is True and verification['attachment_count'] == 4


def test_prepublish_validation_blocks_incomplete_real_defect_before_ado_call(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from agent.database import ExecutionRun, TestCase
    app, sessions = setup_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(bugs, 'SessionLocal', sessions)
    with sessions.begin() as db:
        case = TestCase(id=10, story_id=42, title='Same title as defect', steps_json='[]')
        db.add(case)
        db.add(ExecutionRun(id=1, run_key='rk-1', story_id=42, execution_type='STORY', status='Failed'))
        m = db.get(BugMapping, 1)
        m.test_case_id = 10
        m.title = 'Same title as defect'
        m.reproduction_steps = None
    mock_client = Mock()
    monkeypatch.setattr(bugs, 'AzureDevOpsClient', lambda: mock_client)
    resp = app.test_client().post('/api/dashboard/defects/1/approve', json=payload(), headers={'X-Defect-Approver-Token': 'fixture-token'})
    assert resp.status_code == 400
    assert 'validation failed' in resp.json['error'].lower()
    mock_client.request.assert_not_called()
    with sessions() as db:
        assert db.get(BugMapping, 1).status == 'PENDING_APPROVAL'

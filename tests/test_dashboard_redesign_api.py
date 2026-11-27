"""Tests for TestBeyond Enterprise Indigo dashboard APIs and Story Workspace execution."""
import json
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import (
    Base,
    ExecutionRun,
    FailureAnalysis,
    GeneratedScript,
    TestCase as CaseRecord,
    TestExecutionResult as ResultRecord,
    UserStory,
    WebhookEvent,
)
from agent.services.script_versions import approve_current_version, snapshot_script
from agent.web import dashboard


def _setup_app(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + (tmp_path / "dash.db").as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    root = tmp_path / "automation"
    gen = root / "tests" / "generated"
    gen.mkdir(parents=True)

    approved_src = "import { test, expect } from '@playwright/test';\ntest('ok', async ({ page }) => { await page.goto('/'); });\n"
    unapproved_src = "import { test, expect } from '@playwright/test';\ntest('pending', async ({ page }) => { await page.goto('/'); });\n"
    p1 = gen / "c1.spec.ts"
    p2 = gen / "c2.spec.ts"
    p1.write_text(approved_src, encoding="utf-8")
    p2.write_text(unapproved_src, encoding="utf-8")

    with sessions.begin() as db:
        db.add(UserStory(work_item_id=43, title="Discount Coupon Application", state="Active", board_column="QA", current_stage="AUTOMATION_READY", last_processed_rev=6))
        db.add(
            WebhookEvent(
                event_id="evt-43",
                work_item_id=43,
                event_type="workitem.updated",
                board_column="QA",
                status="PROCESSED",
                payload_json=json.dumps({
                    "resource": {
                        "revision": {
                            "fields": {
                                "System.Description": "<p>Apply <b>SAVE10</b><script>alert(1)</script></p>",
                                "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>10% discount on orders &gt;= 1000</li></ul>",
                                "System.AreaPath": "QA-Agent-Demo",
                                "System.IterationPath": "QA-Agent-Demo\\Sprint 1",
                            }
                        }
                    }
                }),
            )
        )
        c1 = CaseRecord(story_id=43, ado_test_case_id=83, title="Apply SAVE10", description="10% discount", steps_json="[]", feasibility_status="Automation Ready")
        c2 = CaseRecord(story_id=43, ado_test_case_id=84, title="Below threshold", description="No discount", steps_json="[]", feasibility_status="Automation Ready")
        db.add_all([c1, c2])
        db.flush()

        s1 = GeneratedScript(story_id=43, test_case_id=c1.id, file_path=str(p1), script_content=approved_src, validation_status="VALIDATED", approval_status="MANUAL_REVIEW")
        s2 = GeneratedScript(story_id=43, test_case_id=c2.id, file_path=str(p2), script_content=unapproved_src, validation_status="VALIDATED", approval_status="MANUAL_REVIEW")
        db.add_all([s1, s2])
        db.flush()

        v1, _ = snapshot_script(db, s1, approved_src, "test")
        snapshot_script(db, s2, unapproved_src, "test")
        approve_current_version(db, s1, v1.id, v1.content_hash, "qa_reviewer")

        run = ExecutionRun(id=10, run_key="run-10", story_id=43, execution_type="STORY", status="Failed", total_tests=1, passed_tests=0, failed_tests=1)
        db.add(run)
        db.flush()
        res = ResultRecord(execution_run_id=10, story_id=43, test_case_id=c1.id, ado_test_case_id=83, test_title="Apply SAVE10", script_version_id=v1.id, status="Failed", actual_result="Discount 50")
        db.add(res)
        db.flush()
        db.add(FailureAnalysis(result_id=res.id, category="Application defect", summary="5% instead of 10%", probable_root_cause="Wrong divisor", bug_recommended=1))

    monkeypatch.setattr(dashboard, "SessionLocal", sessions)
    monkeypatch.setattr(dashboard.settings, "get_playwright_dir", lambda: root)
    monkeypatch.setattr(dashboard.settings, "SCRIPT_APPROVER_ID", "qa_reviewer")
    monkeypatch.setattr(dashboard.settings, "SCRIPT_APPROVER_TOKEN", "secret-token")
    monkeypatch.setattr(dashboard.settings, "TEST_BASE_URL", "http://127.0.0.1:5001")
    monkeypatch.setattr(dashboard.settings, "TEST_ENVIRONMENT", "local-demo")

    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    return app.test_client(), sessions


def test_stories_details_test_cases_failures_and_status_enrichment(tmp_path, monkeypatch):
    client, _ = _setup_app(tmp_path, monkeypatch)

    stories = client.get("/api/dashboard/stories").json
    assert len(stories) == 1
    assert stories[0]["approved_scripts_count"] == 1
    assert stories[0]["manual_review_scripts_count"] == 1
    assert stories[0]["latest_story_run"]["id"] == 10

    det = client.get("/api/dashboard/stories/43/details").json
    assert "<script>" not in det["story"]["description"]
    assert "Apply SAVE10" in det["story"]["description"]
    assert "10% discount on orders >= 1000" in det["story"]["acceptance_criteria"]
    assert len(det["test_cases"]) == 2
    by_ado = {c["ado_test_case_id"]: c for c in det["test_cases"]}
    assert by_ado[83]["executable"] is True
    assert by_ado[84]["executable"] is False
    assert "MANUAL_REVIEW" in by_ado[84]["ineligibility_reason"]

    cases = client.get("/api/dashboard/test-cases").json
    assert len(cases) == 2 and cases[0]["story_title"] == "Discount Coupon Application"

    failures = client.get("/api/dashboard/failures").json
    assert len(failures) == 1 and failures[0]["failure_analysis"]["category"] == "Application defect"

    status = client.get("/api/dashboard/settings/status").json
    assert status["playwright_browser"] == "chromium"
    assert "secret-token" not in json.dumps(status)


def test_story_workspace_execute_validates_auth_eligibility_and_duplicate_runs(tmp_path, monkeypatch):
    client, sessions = _setup_app(tmp_path, monkeypatch)
    queued_calls = []
    monkeypatch.setattr(dashboard, "PlaywrightExecutionService", lambda: type("Svc", (), {"queue": lambda self, sid, etype, sids: queued_calls.append((sid, etype, sids)) or 99})())

    # Unauthenticated rejected
    r_unauth = client.post("/api/dashboard/stories/43/execute", json={"confirm": True, "operator_id": "qa_reviewer"})
    assert r_unauth.status_code == 403

    # Unapproved case rejected
    with sessions() as db:
        c2 = db.query(CaseRecord).filter_by(ado_test_case_id=84).one()
        c1 = db.query(CaseRecord).filter_by(ado_test_case_id=83).one()
        c1_id, c2_id = c1.id, c2.id

    r_inelig = client.post(
        "/api/dashboard/stories/43/execute",
        headers={"X-Script-Approver-Token": "secret-token"},
        json={"confirm": True, "operator_id": "qa_reviewer", "test_case_ids": [c2_id]},
    )
    assert r_inelig.status_code == 409

    # Selected approved case queued cleanly
    r_ok = client.post(
        "/api/dashboard/stories/43/execute",
        headers={"X-Script-Approver-Token": "secret-token"},
        json={"confirm": True, "operator_id": "qa_reviewer", "test_case_ids": [c1_id]},
    )
    assert r_ok.status_code == 202
    assert r_ok.json["execution_run_id"] == 99
    assert r_ok.json["execution_type"] == "MANUAL"
    assert len(queued_calls) == 1

    # Active run duplicate prevention
    with sessions.begin() as db:
        db.add(ExecutionRun(id=99, run_key="run-99", story_id=43, execution_type="MANUAL", status="Running"))
    r_dup = client.post(
        "/api/dashboard/stories/43/execute",
        headers={"X-Script-Approver-Token": "secret-token"},
        json={"confirm": True, "operator_id": "qa_reviewer"},
    )
    assert r_dup.status_code == 409


def test_dashboard_modular_js_files_parse_cleanly():
    from pathlib import Path
    import subprocess

    js_dir = Path(__file__).resolve().parents[1] / "agent" / "static" / "js"
    js_files = sorted(js_dir.glob("*.js"))
    assert len(js_files) >= 4
    for js_file in js_files:
        proc = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True, timeout=15)
        assert proc.returncode == 0, f"{js_file.name}: {proc.stderr}"


def test_script_review_scope_and_readonly_ado_metadata_freshness(tmp_path, monkeypatch):
    client, sessions = _setup_app(tmp_path, monkeypatch)
    monkeypatch.setattr(dashboard, "load_application_context", lambda: {"regression_story_ids": [43]})
    dashboard._LIVE_ADO_META_CACHE.clear()

    # Add an out-of-scope historical script (story 777) and newer webhook event on story 43
    with sessions.begin() as db:
        story = db.query(UserStory).filter_by(work_item_id=43).one()
        story.board_column = "Code Review"
        story.current_stage = "QA_EXECUTION_QUEUED"
        c_hist = CaseRecord(story_id=777, ado_test_case_id=7771, title="Historical Case", description="", steps_json="[]", feasibility_status="Automation Ready")
        db.add(c_hist)
        db.flush()
        db.add(
            GeneratedScript(
                story_id=777,
                test_case_id=c_hist.id,
                file_path="tests/generated/historical_777.spec.ts",
                script_content="test('hist', async () => {});",
                validation_status="VALIDATED",
                approval_status="MANUAL_REVIEW",
            )
        )
        db.add(
            WebhookEvent(
                event_id="evt-43-rev6",
                work_item_id=43,
                event_type="workitem.updated",
                status="RECEIVED",
                payload_json=json.dumps({
                    "resource": {
                        "rev": 6,
                        "revision": {
                            "rev": 6,
                            "fields": {
                                "System.BoardColumn": "QA",
                                "System.State": "Active",
                            },
                        },
                    }
                }),
            )
        )

    reviews = client.get("/api/dashboard/script-reviews").json
    in_scope = [r for r in reviews if r["in_execution_scope"]]
    out_of_scope = [r for r in reviews if not r["in_execution_scope"]]
    assert len(in_scope) == 2
    assert len(out_of_scope) == 1 and out_of_scope[0]["story_id"] == 777
    assert out_of_scope[0]["scope_status"] == "OUT_OF_SCOPE_HISTORICAL"

    class _FakeResp:
        def json(self):
            return {
                "value": [
                    {
                        "id": 43,
                        "rev": 6,
                        "fields": {
                            "System.Title": "Discount Coupon Application",
                            "System.State": "Active",
                            "System.BoardColumn": "QA",
                            "System.ChangedDate": "2026-11-26T17:16:14.673Z",
                            "System.Description": "<p>Live ADO desc</p>",
                            "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>Rule 1</li></ul>",
                        },
                    }
                ]
            }

    class _FakeClient:
        def request(self, method, endpoint, **kwargs):
            assert method == "GET"
            assert endpoint == "wit/workitems"
            return _FakeResp()

    import agent.azure_devops.client as ado_client_mod
    monkeypatch.setattr(ado_client_mod, "AzureDevOpsClient", _FakeClient)

    live_res = client.get("/api/dashboard/stories/live-metadata?refresh=1").json
    assert live_res["items"]["43"]["board_column"] == "QA"
    assert live_res["items"]["43"]["rev"] == 6

    stories = client.get("/api/dashboard/stories").json
    s43 = stories[0]
    assert s43["board_column"] == "Code Review"
    assert s43["last_processed_rev"] == 6 and s43["last_synced_at"] is not None
    assert s43["latest_webhook_rev"] == 6
    assert s43["latest_webhook_column"] == "QA"
    assert s43["live_ado"]["board_column"] == "QA"
    assert s43["live_ado"]["rev"] == 6
    assert s43["stage_is_historical"] is True
    assert "Historical trigger" in s43["stage_label"]

    det43 = client.get("/api/dashboard/stories/43/details").json
    assert det43["story"]["live_ado"]["rev"] == 6
    assert det43["story"]["latest_webhook_column"] == "QA"
    assert det43["story"]["stage_is_historical"] is True

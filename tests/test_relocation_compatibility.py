from pathlib import Path
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.config import settings
from agent.database import Base, ExecutionRun, TestExecutionResult as Result
from agent.web import dashboard


def test_resolve_relocated_path_maps_old_automation_and_evidence_paths(tmp_path):
    pw_root = tmp_path / "automation"
    target_script = pw_root / "tests" / "generated" / "sample.spec.ts"
    target_script.parent.mkdir(parents=True)
    target_script.write_text("test('ok', async () => {});\n", encoding="utf-8")

    old_script = r"C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent\automation\tests\generated\sample.spec.ts"
    resolved_script = settings.resolve_relocated_path(old_script, root=pw_root)
    assert resolved_script == target_script.resolve()

    ev_root = tmp_path / "demo_evidence"
    target_report = ev_root / "run-1" / "results.json"
    target_report.parent.mkdir(parents=True)
    target_report.write_text("{}", encoding="utf-8")

    old_report = r"C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent\demo_evidence\run-1\results.json"
    resolved_report = settings.resolve_relocated_path(old_report, root=ev_root, marker_dir="demo_evidence")
    assert resolved_report == target_report.resolve()


def test_resolve_relocated_path_rejects_traversal_outside_root(tmp_path):
    pw_root = tmp_path / "automation"
    pw_root.mkdir(parents=True)
    secret = tmp_path / "secret.txt"
    secret.write_text("do-not-read", encoding="utf-8")

    evil = r"C:\old\automation\..\..\secret.txt"
    resolved = settings.resolve_relocated_path(evil, root=pw_root)
    assert resolved is not None
    assert pw_root.resolve() not in resolved.parents


def test_relocated_historical_execution_artifacts_resolve_in_dashboard(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + (tmp_path / "qa.db").as_posix())
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    root = tmp_path / "automation"
    directory = root / "execution-artifacts" / "run-relocated"
    (directory / "html-report").mkdir(parents=True)
    (directory / "results.json").write_text("{}", encoding="utf-8")
    (directory / "html-report" / "index.html").write_text("<html></html>", encoding="utf-8")
    (directory / "shot.png").write_bytes(b"png")

    old_run_dir = r"C:\Bangalore Summit Projects\AI-powered_Autonomous_QA_Agent\automation\execution-artifacts\run-relocated"
    old_shot = old_run_dir + r"\shot.png"
    with sessions.begin() as db:
        db.add(ExecutionRun(id=1, run_key="relocated", execution_type="STORY", status="Failed", story_id=43, report_path=old_run_dir))
        db.add(Result(execution_run_id=1, status="Failed", screenshot_path=old_shot))

    monkeypatch.setattr(dashboard, "SessionLocal", sessions)
    monkeypatch.setattr(dashboard.settings, "get_playwright_dir", lambda: root)
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()

    details = client.get("/api/dashboard/executions/1").json
    assert details["run"]["report_url"] is not None
    assert details["run"]["html_report_url"] is not None
    assert details["results"][0]["screenshot_url"] is not None
    assert client.get(details["run"]["report_url"]).status_code == 200
    assert client.get(details["results"][0]["screenshot_url"]).status_code == 200

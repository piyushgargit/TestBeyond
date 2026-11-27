"""Tests for the evidence-based Intelligent Approval quality evaluation engine."""
from datetime import datetime, timedelta, timezone
import hashlib
import json

from flask import Flask
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from agent.azure_devops import bugs
from agent.database import (
    AuditLog,
    Base,
    BugMapping,
    ExecutionRun,
    GeneratedScript,
    ScriptQualityEvaluation,
    ScriptVersionApproval,
    ScriptVersionValidation,
    TestCase as CaseRecord,
    TestExecutionResult as ExecutionResult,
    UserStory,
    init_db,
)
from agent.services import approval_policy, quality_evaluation
from agent.services.approval_policy import apply_configured_policy, authorization_source_for_version, set_policy
from agent.services.script_versions import approve_current_version, snapshot_script
from agent.web import dashboard


VALID_SOURCE = """/** Context-verified ShopEase login workflow. */
import { test, expect } from '@playwright/test';
test("Valid credentials login reaches dashboard", async ({ page }) => {
  const email = `qa-login-${Date.now()}-${Math.random().toString(36).slice(2)}@shopease.test`;
  await page.goto('/register');
  await page.getByLabel('Email').fill(email);
  await page.goto('/login');
  await page.getByLabel('Email').fill(email);
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('account-dashboard')).toContainText('Welcome');
});
"""

CONTEXT_FIXTURE = {
    "application_name": "ShopEase",
    "routes": {"catalog": "/", "register": "/register", "login": "/login", "dashboard": "/dashboard"},
    "workflows": {"login": {"supported": True}},
    "regression_story_ids": [37],
}


def _seed_valid_script(tmp_path, monkeypatch, *, source=VALID_SOURCE, feasibility="Automation Ready", ac_source="Acceptance Criteria: Valid login reaches dashboard."):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    init_db(engine)
    sessions = sessionmaker(bind=engine)
    path = tmp_path / "login.spec.ts"
    path.write_text(source, encoding="utf-8")
    monkeypatch.setattr(quality_evaluation.settings, "get_playwright_dir", lambda: tmp_path)
    monkeypatch.setattr(quality_evaluation.settings, "TEST_BASE_URL", "http://127.0.0.1:5001")
    monkeypatch.setattr(quality_evaluation.settings, "TEST_ENVIRONMENT", "local-demo")
    monkeypatch.setattr(quality_evaluation.settings, "TRUSTED_TEST_BASE_URLS", "")
    monkeypatch.setattr(quality_evaluation, "load_application_context", lambda: CONTEXT_FIXTURE)
    monkeypatch.setattr(approval_policy, "load_application_context", lambda: CONTEXT_FIXTURE)

    with sessions.begin() as db:
        db.add(UserStory(work_item_id=37, title="[QA Agent Demo] User Login"))
        case = CaseRecord(
            story_id=37,
            ado_test_case_id=51,
            title="Valid credentials login reaches dashboard",
            description="Verify valid customer login navigates to dashboard.",
            source=ac_source,
            feasibility_status=feasibility,
            steps_json=json.dumps([{"step_number": 1, "action": "Enter valid login credentials", "expected_result": "Welcome message displays"}]),
            test_data_json=json.dumps([{"name": "Email", "value": "unique", "type": "Required"}]),
        )
        db.add(case)
        db.flush()
        ev = json.dumps({"checks": {"structural_checks": "passed", "typescript_compilation": "passed"}})
        script = GeneratedScript(
            story_id=37,
            test_case_id=case.id,
            file_path=str(path),
            script_content=source,
            validation_status="VALIDATED",
            approval_status="MANUAL_REVIEW",
        )
        db.add(script)
        version, _ = snapshot_script(db, script, source, "fixture", validation_status="VALIDATED", validation_evidence=ev)
        db.add(ScriptVersionValidation(version_id=version.id, content_hash=version.content_hash, status="VALIDATED", evidence=ev))
        db.add(ExecutionRun(id=1, run_key="r1", story_id=37, execution_type="STORY", status="Passed"))
        db.add(ExecutionResult(execution_run_id=1, story_id=37, test_case_id=case.id, script_version_id=version.id, status="Passed"))
        ids = (script.id, version.id, case.id)
    return engine, sessions, path, ids


def _ok_llm(*_args, **_kwargs):
    return {"aligned": True, "assertions_sufficient": True, "test_data_safe": True, "rationale": "Verified alignment.", "gaps": [], "provider_info": "mock:gpt"}


def test_eligible_script_passes_without_manual_attestations_and_records_policy_source(tmp_path, monkeypatch):
    _, sessions, _, (script_id, version_id, _) = _seed_valid_script(tmp_path, monkeypatch)
    with sessions.begin() as db:
        script = db.get(GeneratedScript, script_id)
        evaluation = quality_evaluation.evaluate_script_version_quality(db, script, use_llm=True, persist=True, llm_evaluator=_ok_llm)
        assert evaluation["outcome"] == "ELIGIBLE_FOR_POLICY_APPROVAL"
        assert evaluation["counts"]["failed"] == 0 and evaluation["counts"]["unverified"] == 0
        # Read-only evaluation does not approve in MANUAL mode.
        assert script.approval_status == "MANUAL_REVIEW"

        # Enable INTELLIGENT mode -> policy authorizes exact version without 5 manual checkboxes.
        set_policy(db, "INTELLIGENT", "operator-1", "Enable intelligent mode")
        res = apply_configured_policy(db, script, use_llm=True, persist_evaluation=True)
        assert res["decision"] == "APPROVED_BY_POLICY"
        assert res["authorization_source"] == "POLICY"
        assert script.approval_status == "APPROVED"
        from agent.database import ScriptVersion
        sv = db.get(ScriptVersion, version_id)
        assert authorization_source_for_version(db, script, sv) == "POLICY"
        audit = db.query(AuditLog).filter_by(stage="AUTOMATION_POLICY_DECISION").order_by(AuditLog.id.desc()).first()
        msg = json.loads(audit.message)
        assert msg["authorization_source"] == "POLICY" and msg["policy_version"] == quality_evaluation.POLICY_VERSION


def test_missing_ac_weak_assertions_and_pending_feasibility_route_to_human_review(tmp_path, monkeypatch):
    # 1. Missing AC source (Inferred Assumption only)
    _, sessions, _, (script_id, _, _) = _seed_valid_script(tmp_path, monkeypatch, ac_source="Inferred Assumption")
    with sessions() as db:
        ev = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, script_id), use_llm=True, llm_evaluator=_ok_llm)
        assert ev["outcome"] == "HUMAN_REVIEW_REQUIRED"
        assert any("Inferred Assumption" in r for r in ev["human_intervention_reasons"])

    # 2. Weak / trivial assertions
    weak_src = VALID_SOURCE.replace("await expect(page.getByTestId('account-dashboard')).toContainText('Welcome');", "expect(true).toBe(true);")
    _, sessions2, _, (sid2, _, _) = _seed_valid_script(tmp_path, monkeypatch, source=weak_src)
    with sessions2() as db:
        ev2 = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid2), use_llm=True, llm_evaluator=_ok_llm)
        assert ev2["outcome"] == "HUMAN_REVIEW_REQUIRED"
        assert any("meaningful business assertions" in r for r in ev2["human_intervention_reasons"])

    # 3. Pending feasibility
    _, sessions3, _, (sid3, _, _) = _seed_valid_script(tmp_path, monkeypatch, feasibility="PENDING")
    with sessions3() as db:
        ev3 = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid3), use_llm=True, llm_evaluator=_ok_llm)
        assert ev3["outcome"] == "HUMAN_REVIEW_REQUIRED"


def test_unsafe_operations_hash_mismatch_and_failed_execution_are_blocked(tmp_path, monkeypatch):
    # 1. Unsafe /reset-demo
    unsafe_src = VALID_SOURCE + "\n  await page.request.post('/reset-demo');\n"
    _, sessions, _, (sid1, _, _) = _seed_valid_script(tmp_path, monkeypatch, source=unsafe_src)
    with sessions() as db:
        ev = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid1), use_llm=True, llm_evaluator=_ok_llm)
        assert ev["outcome"] == "BLOCKED"

    # 2. Disk hash mismatch
    _, sessions2, path2, (sid2, _, _) = _seed_valid_script(tmp_path, monkeypatch)
    path2.write_text(VALID_SOURCE + "\n// tampered\n", encoding="utf-8")
    with sessions2() as db:
        ev2 = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid2), use_llm=True, llm_evaluator=_ok_llm)
        assert ev2["outcome"] == "BLOCKED"

    # 3. Failed Chromium execution on current version
    _, sessions3, _, (sid3, vid3, cid3) = _seed_valid_script(tmp_path, monkeypatch)
    with sessions3.begin() as db:
        db.add(ExecutionResult(execution_run_id=2, story_id=37, test_case_id=cid3, script_version_id=vid3, status="Failed"))
    with sessions3() as db:
        ev3 = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid3), use_llm=True, llm_evaluator=_ok_llm)
        assert ev3["outcome"] == "BLOCKED"


def test_stale_execution_evidence_and_llm_unavailability_route_to_human_review(tmp_path, monkeypatch):
    engine, sessions, _, (sid, vid, _) = _seed_valid_script(tmp_path, monkeypatch)
    # 1. Execution result predating current version -> HUMAN_REVIEW_REQUIRED
    with sessions.begin() as db:
        res = db.query(ExecutionResult).one()
        res.created_at = datetime.now(timezone.utc) - timedelta(days=2)
    with sessions() as db:
        ev_pre = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid), use_llm=True, llm_evaluator=_ok_llm)
        assert ev_pre["outcome"] == "HUMAN_REVIEW_REQUIRED"
        assert any("predates" in r for r in ev_pre["human_intervention_reasons"])

    # 2. Execution result older than freshness window (168h) even if after version creation -> HUMAN_REVIEW_REQUIRED
    with engine.begin() as conn:
        conn.execute(text("DROP TRIGGER IF EXISTS immutable_script_versions_update"))
        old_ver = (datetime.now(timezone.utc) - timedelta(days=11)).replace(tzinfo=None).isoformat(sep=" ")
        conn.execute(text("UPDATE script_versions SET created_at=:ts WHERE id=:vid"), {"ts": old_ver, "vid": vid})
    with sessions.begin() as db:
        res = db.query(ExecutionResult).one()
        res.created_at = datetime.now(timezone.utc) - timedelta(days=10)
    with sessions() as db:
        ev = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid), use_llm=True, llm_evaluator=_ok_llm)
        assert ev["outcome"] == "HUMAN_REVIEW_REQUIRED"
        assert any("older than" in r for r in ev["human_intervention_reasons"])

    # 2. Fresh result, but LLM unavailable -> fails closed to HUMAN_REVIEW_REQUIRED without crashing
    with sessions.begin() as db:
        res = db.query(ExecutionResult).one()
        res.created_at = datetime.now(timezone.utc)
    def offline_llm(*_args, **_kwargs):
        raise RuntimeError("Provider offline")
    with sessions() as db:
        ev2 = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid), use_llm=True, llm_evaluator=offline_llm)
        assert ev2["outcome"] == "HUMAN_REVIEW_REQUIRED"
        sem_gate = next(g for g in ev2["gates"] if g["gate_id"] == "semantic_llm_quality_review")
        assert sem_gate["status"] == "UNVERIFIED" and "Provider offline" in (sem_gate["limitations"] or "")


def test_dashboard_evaluate_endpoint_and_policy_switch_reconciliation(tmp_path, monkeypatch):
    engine, sessions, _, (sid, vid, _) = _seed_valid_script(tmp_path, monkeypatch)
    monkeypatch.setattr(dashboard, "SessionLocal", sessions)
    monkeypatch.setattr(dashboard.settings, "SCRIPT_APPROVER_ID", "op")
    monkeypatch.setattr(dashboard.settings, "SCRIPT_APPROVER_TOKEN", "op-secret")
    monkeypatch.setattr(quality_evaluation, "_evaluate_semantic_with_llm", _ok_llm)
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()

    # Read-only Evaluate All Current Versions persists evaluation without changing MANUAL policy or approving
    eval_res = client.post("/api/dashboard/scripts/evaluate", json={"use_llm": True})
    assert eval_res.status_code == 200
    assert eval_res.json["policy"] == "MANUAL"
    assert eval_res.json["quality_summary"]["eligible_for_policy_approval"] == 1
    assert eval_res.json["counts"]["approved"] == 0

    # Immutability check on persisted ScriptQualityEvaluation (ORM + SQLite trigger)
    with sessions() as db:
        stored = db.query(ScriptQualityEvaluation).one()
        with pytest.raises(ValueError):
            stored.outcome = "BLOCKED"
            db.flush()
    with pytest.raises(IntegrityError):
        with engine.begin() as conn:
            conn.execute(text("UPDATE script_quality_evaluations SET outcome='BLOCKED'"))

    # Explicitly enabling INTELLIGENT mode authorizes eligible version via cached semantic evaluation
    headers = {"X-Script-Approver-Token": "op-secret"}
    pol_res = client.post(
        "/api/dashboard/settings/automation-policy",
        json={"mode": "INTELLIGENT", "operator_id": "op", "reason": "Verified rollout", "confirm": True},
        headers=headers,
    )
    assert pol_res.status_code == 200 and pol_res.json["mode"] == "INTELLIGENT"
    assert pol_res.json["reconciliation"]["authorized"] == 1
    reviews = client.get("/api/dashboard/script-reviews").json
    assert reviews[0]["authorization_status"] == "APPROVED" and reviews[0]["authorization_source"] == "POLICY"

    # Switching back to MANUAL revokes policy-derived approval
    back = client.post(
        "/api/dashboard/settings/automation-policy",
        json={"mode": "MANUAL", "operator_id": "op", "reason": "Return to manual", "confirm": True},
        headers=headers,
    )
    assert back.status_code == 200 and back.json["reconciliation"]["revoked"] == 1
    assert client.get("/api/dashboard/script-reviews").json[0]["authorization_status"] == "MANUAL_REVIEW"


@pytest.mark.parametrize("mode", ["MANUAL", "INTELLIGENT", "AUTONOMOUS"])
def test_defect_creation_always_requires_human_approval_in_every_mode(tmp_path, monkeypatch, mode):
    _, sessions, _, (sid, vid, cid) = _seed_valid_script(tmp_path, monkeypatch)
    with sessions.begin() as db:
        set_policy(db, mode, "op", "test mode")
        res = db.query(ExecutionResult).one()
        db.add(BugMapping(id=1, fingerprint="fp-defect", story_id=37, test_case_id=cid, execution_run_id=1, result_id=res.id, title="Defect", proposal_version=1, status="PENDING_APPROVAL"))
    monkeypatch.setattr(dashboard, "SessionLocal", sessions)
    monkeypatch.setattr(dashboard.settings, "DEFECT_APPROVER_ID", "defect-human")
    monkeypatch.setattr(dashboard.settings, "DEFECT_APPROVER_TOKEN", "defect-token")
    app = Flask(__name__)
    app.register_blueprint(dashboard.dashboard_bp)
    client = app.test_client()
    assert client.post("/api/dashboard/defects/1/approve", json={"operator_id": "defect-human", "confirm": True, "approval_reason": "auto", "proposal_version": 1}).status_code == 403
    with pytest.raises(PermissionError):
        bugs.create_bug("Defect", "desc", approved_mapping_id=1)


def test_unchanged_version_reuses_cache_and_records_telemetry(tmp_path, monkeypatch):
    _, sessions, _, (sid, vid, _) = _seed_valid_script(tmp_path, monkeypatch)
    calls = {"count": 0}

    def counted_llm(*_args, **_kwargs):
        calls["count"] += 1
        return {
            "aligned": True,
            "assertions_sufficient": True,
            "test_data_safe": True,
            "rationale": "Aligned.",
            "gaps": [],
            "provider_info": "mock:gpt-4o",
            "token_usage": {"prompt_tokens": 110, "completion_tokens": 25, "total_tokens": 135},
        }

    with sessions.begin() as db:
        script = db.get(GeneratedScript, sid)
        first = quality_evaluation.evaluate_script_version_quality(db, script, use_llm=True, persist=True, llm_evaluator=counted_llm)
        assert calls["count"] == 1
        assert first["cache_reused"] is False
        assert first["reevaluation_reason"] == "initial_evaluation"
        assert first["token_usage"] == {"prompt_tokens": 110, "completion_tokens": 25, "total_tokens": 135}
        assert isinstance(first["duration_ms"], int) and first["duration_ms"] >= 0
        assert db.query(ScriptQualityEvaluation).count() == 1

        # Second evaluation on same unchanged version must reuse cache and avoid duplicate DB rows & LLM calls.
        second = quality_evaluation.evaluate_script_version_quality(db, script, use_llm=True, persist=True, llm_evaluator=counted_llm)
        assert calls["count"] == 1
        assert second["cache_reused"] is True
        assert second["reevaluation_reason"] == "semantic_cache_reused"
        assert second["token_usage"] == {"prompt_tokens": 110, "completion_tokens": 25, "total_tokens": 135}
        assert db.query(ScriptQualityEvaluation).count() == 1

        # Forced reevaluation invokes LLM again and appends an audit record.
        third = quality_evaluation.evaluate_script_version_quality(db, script, use_llm=True, force_llm=True, persist=True, llm_evaluator=counted_llm)
        assert calls["count"] == 2
        assert third["cache_reused"] is False
        assert third["reevaluation_reason"] == "forced_reevaluation"
        assert db.query(ScriptQualityEvaluation).count() == 2


def test_app_and_env_failures_do_not_block_when_script_has_passing_evidence(tmp_path, monkeypatch):
    from agent.database import FailureAnalysis
    _, sessions, _, (sid, vid, cid) = _seed_valid_script(tmp_path, monkeypatch)
    with sessions.begin() as db:
        r_app = ExecutionResult(execution_run_id=2, story_id=37, test_case_id=cid, script_version_id=vid, status="Failed", error_message="Expected 10% received 5%")
        r_env = ExecutionResult(execution_run_id=3, story_id=37, test_case_id=cid, script_version_id=vid, status="Timed Out", error_message="503 Service Unavailable")
        db.add_all([r_app, r_env])
        db.flush()
        db.add(FailureAnalysis(result_id=r_app.id, category="Application defect", summary="5% vs 10%", supporting_evidence="5% vs 10%", bug_recommended=1))
        db.add(FailureAnalysis(result_id=r_env.id, category="Environment failure", summary="503", supporting_evidence="503", bug_recommended=0))
    with sessions() as db:
        ev = quality_evaluation.evaluate_script_version_quality(db, db.get(GeneratedScript, sid), use_llm=True, llm_evaluator=_ok_llm)
        assert ev["outcome"] == "ELIGIBLE_FOR_POLICY_APPROVAL"
        gate12 = next(g for g in ev["gates"] if g["gate_id"] == "exact_version_chromium_execution")
        assert gate12["status"] == "PASSED" and "excluded from blocking" in gate12["explanation"]

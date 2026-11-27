# -*- coding: utf-8 -*-
"""
Database models and persistence layer for QA Agent.
Uses SQLAlchemy 2.0 with SQLite.
"""

from datetime import datetime, timezone
import json
import logging
from typing import Optional, List, Dict, Any

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    event,
    select,
    update,
    text,
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session

from agent.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(128), unique=True, index=True, nullable=False)
    work_item_id = Column(Integer, index=True, nullable=False)
    event_type = Column(String(64), nullable=False)
    board_column = Column(String(128), nullable=True)
    status = Column(String(32), default="RECEIVED")  # RECEIVED, PROCESSED, DUPLICATE, FAILED
    payload_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class UserStory(Base):
    __tablename__ = "user_stories"

    work_item_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(512), nullable=False)
    state = Column(String(64), nullable=True)
    board_column = Column(String(128), nullable=True)
    last_processed_rev = Column(Integer, default=0)
    ac_hash = Column(String(64), nullable=True)
    current_stage = Column(String(64), default="INGESTED")  # CODE_REVIEW, CASES_CREATED, QA_DONE, AUTOMATION_READY
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    test_cases = relationship("TestCase", back_populates="story", cascade="all, delete-orphan")
    scripts = relationship("GeneratedScript", back_populates="story", cascade="all, delete-orphan")


class TestCase(Base):
    __tablename__ = "test_cases"
    # This is an ORM entity, not a pytest test class imported by test modules.
    __test__ = False

    id = Column(Integer, primary_key=True, autoincrement=True)
    ado_test_case_id = Column(Integer, index=True, nullable=True)
    story_id = Column(Integer, ForeignKey("user_stories.work_item_id"), nullable=False)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    preconditions_json = Column(Text, nullable=True)
    test_data_json = Column(Text, nullable=True)
    assumptions_json = Column(Text, nullable=True)
    steps_json = Column(Text, nullable=False)
    priority = Column(String(32), default="2")
    source = Column(String(64), default="Explicit Requirement")
    feasibility_status = Column(String(64), default="PENDING")
    block_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    story = relationship("UserStory", back_populates="test_cases")
    scripts = relationship("GeneratedScript", back_populates="test_case")


class GeneratedScript(Base):
    __tablename__ = "generated_scripts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    story_id = Column(Integer, ForeignKey("user_stories.work_item_id"), nullable=False)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    file_path = Column(String(512), nullable=False)
    script_content = Column(Text, nullable=False)
    validation_status = Column(String(64), default="PENDING")  # PENDING, VALIDATED, FAILED
    validation_errors = Column(Text, nullable=True)
    approval_status = Column(String(32), default="MANUAL_REVIEW")  # APPROVED, MANUAL_REVIEW, REJECTED
    tags_json = Column(Text, nullable=True)
    current_version_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    story = relationship("UserStory", back_populates="scripts")
    test_case = relationship("TestCase", back_populates="scripts")


class ScriptVersion(Base):
    """Immutable source snapshot. Approval decisions are stored separately."""
    __tablename__ = "script_versions"
    __table_args__ = (UniqueConstraint("script_id", "version_number"),)
    id = Column(Integer, primary_key=True)
    script_id = Column(Integer, ForeignKey("generated_scripts.id"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False)
    generation_reason = Column(String(256), nullable=False)
    validation_status = Column(String(64), nullable=False)
    validation_evidence = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ScriptVersionApproval(Base):
    """An explicit decision for exactly one immutable source snapshot."""
    __tablename__ = "script_version_approvals"
    id = Column(Integer, primary_key=True)
    version_id = Column(Integer, ForeignKey("script_versions.id"), nullable=False, index=True)
    content_hash = Column(String(64), nullable=False)
    decision = Column(String(32), nullable=False)
    actor = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ScriptVersionValidation(Base):
    __tablename__ = "script_version_validations"
    id = Column(Integer, primary_key=True)
    version_id = Column(Integer, ForeignKey("script_versions.id"), nullable=False, index=True)
    content_hash = Column(String(64), nullable=False)
    status = Column(String(32), nullable=False)
    evidence = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class RecoveredScriptSource(Base):
    """An independently sourced historical snapshot with no inferred execution link."""
    __tablename__ = "recovered_script_sources"
    __table_args__ = (UniqueConstraint("script_id", "content_hash", "provenance"),)
    id = Column(Integer, primary_key=True)
    script_id = Column(Integer, ForeignKey("generated_scripts.id"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False)
    provenance = Column(String(512), nullable=False)
    recovered_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ScriptQualityEvaluation(Base):
    """Append-only machine-verified quality evaluation snapshot for an exact script version."""
    __tablename__ = "script_quality_evaluations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    script_id = Column(Integer, ForeignKey("generated_scripts.id"), nullable=False, index=True)
    version_id = Column(Integer, ForeignKey("script_versions.id"), nullable=False, index=True)
    content_hash = Column(String(64), nullable=False)
    outcome = Column(String(64), nullable=False)  # ELIGIBLE_FOR_POLICY_APPROVAL, HUMAN_REVIEW_REQUIRED, BLOCKED
    policy_version = Column(String(32), nullable=False, default="v2-evidence-gates")
    gates_json = Column(Text, nullable=False)
    summary_explanation = Column(Text, nullable=False)
    llm_used = Column(Integer, nullable=False, default=0)
    llm_provider_info = Column(String(128), nullable=True)
    duration_ms = Column(Integer, nullable=True)
    token_usage_json = Column(Text, nullable=True)
    reevaluation_reason = Column(String(256), nullable=True)
    evaluated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


@event.listens_for(ScriptVersion, "before_update")
@event.listens_for(ScriptVersion, "before_delete")
@event.listens_for(ScriptVersionApproval, "before_update")
@event.listens_for(ScriptVersionApproval, "before_delete")
@event.listens_for(ScriptVersionValidation, "before_update")
@event.listens_for(ScriptVersionValidation, "before_delete")
@event.listens_for(RecoveredScriptSource, "before_update")
@event.listens_for(RecoveredScriptSource, "before_delete")
@event.listens_for(ScriptQualityEvaluation, "before_update")
@event.listens_for(ScriptQualityEvaluation, "before_delete")
def _reject_script_version_mutation(mapper, connection, target):
    raise ValueError("Script version history and evidence are immutable")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    work_item_id = Column(Integer, nullable=True, index=True)
    stage = Column(String(64), nullable=False)
    status = Column(String(32), nullable=False)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionRun(Base):
    __tablename__ = "execution_runs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    run_key = Column(String(128), unique=True, index=True, nullable=False)
    story_id = Column(Integer, ForeignKey("user_stories.work_item_id"), nullable=True, index=True)
    execution_type = Column(String(32), nullable=False)  # STORY, REGRESSION, MANUAL, RERUN
    status = Column(String(32), default="Queued", index=True)
    browser = Column(String(32), default="chromium")
    environment = Column(String(128), nullable=True)
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    total_tests = Column(Integer, default=0)
    passed_tests = Column(Integer, default=0)
    failed_tests = Column(Integer, default=0)
    skipped_tests = Column(Integer, default=0)
    blocked_tests = Column(Integer, default=0)
    selected_cases = Column(Integer, nullable=True)
    report_path = Column(String(1024), nullable=True)
    error_message = Column(Text, nullable=True)
    cancel_requested = Column(Integer, default=0)
    ado_test_run_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestExecutionResult(Base):
    __tablename__ = "test_execution_results"
    __test__ = False
    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_run_id = Column(Integer, ForeignKey("execution_runs.id"), nullable=False, index=True)
    story_id = Column(Integer, nullable=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=True)
    ado_test_case_id = Column(Integer, nullable=True)
    test_title = Column(String(512), nullable=True)
    script_path = Column(String(1024), nullable=True)
    script_version_id = Column(Integer, ForeignKey("script_versions.id"), nullable=True)
    status = Column(String(32), nullable=False)
    expected_result = Column(Text, nullable=True)
    actual_result = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    stack_trace = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    retry_count = Column(Integer, default=0)
    screenshot_path = Column(String(1024), nullable=True)
    trace_path = Column(String(1024), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionExplanation(Base):
    __tablename__ = 'execution_explanations'
    id = Column(Integer,primary_key=True,autoincrement=True)
    execution_run_id = Column(Integer,ForeignKey('execution_runs.id'),unique=True,nullable=False,index=True)
    facts_json = Column(Text,nullable=False)
    explanation = Column(Text,nullable=False)
    recommendation = Column(Text,nullable=False)
    source = Column(String(64),nullable=False)
    created_at = Column(DateTime,default=lambda: datetime.now(timezone.utc),nullable=False)


class FailureAnalysis(Base):
    __tablename__ = "failure_analyses"
    id = Column(Integer, primary_key=True, autoincrement=True)
    result_id = Column(Integer, ForeignKey("test_execution_results.id"), unique=True, nullable=False)
    category = Column(String(64), nullable=False)
    summary = Column(Text, nullable=False)
    probable_root_cause = Column(Text, nullable=True)
    supporting_evidence = Column(Text, nullable=True)
    severity = Column(String(32), nullable=True)
    priority = Column(String(32), nullable=True)
    recommended_action = Column(Text, nullable=True)
    bug_recommended = Column(Integer, default=0)
    requires_manual_review = Column(Integer, default=1)
    raw_json = Column(Text, nullable=True)


class BugMapping(Base):
    __tablename__ = "bug_mappings"
    id = Column(Integer, primary_key=True, autoincrement=True)
    fingerprint = Column(String(128), unique=True, index=True, nullable=False)
    ado_bug_id = Column(Integer, nullable=True, index=True)
    ado_bug_url = Column(String(1024), nullable=True)
    story_id = Column(Integer, nullable=True)
    test_case_id = Column(Integer, nullable=True)
    execution_run_id = Column(Integer, nullable=True)
    result_id = Column(Integer, nullable=True)
    status = Column(String(32), default="PENDING_APPROVAL")
    title = Column(String(512), nullable=True)
    severity = Column(String(32), nullable=True)
    priority = Column(String(32), nullable=True)
    proposal_description = Column(Text, nullable=True)
    reproduction_steps = Column(Text, nullable=True)
    business_impact = Column(Text, nullable=True)
    expected_text = Column(Text, nullable=True)
    actual_text = Column(Text, nullable=True)
    proposal_version = Column(Integer, default=1, nullable=False)
    approval_actor = Column(String(128), nullable=True)
    approval_reason = Column(Text, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectApprovalAudit(Base):
    __tablename__ = "defect_approval_audit"
    id = Column(Integer, primary_key=True, autoincrement=True)
    defect_mapping_id = Column(Integer, ForeignKey("bug_mappings.id"), nullable=False, index=True)
    proposal_version = Column(Integer, nullable=False)
    action = Column(String(64), nullable=False)
    from_status = Column(String(32), nullable=True)
    to_status = Column(String(32), nullable=False)
    actor = Column(String(128), nullable=True)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Notification(Base):
    """Persisted, user-visible lifecycle notifications; never a source of action."""
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(64), nullable=False, index=True)
    severity = Column(String(32), default="info")
    title = Column(String(512), nullable=False)
    message = Column(Text, nullable=False)
    story_id = Column(Integer, nullable=True, index=True)
    execution_run_id = Column(Integer, nullable=True, index=True)
    defect_mapping_id = Column(Integer, nullable=True, index=True)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)


class LLMConfiguration(Base):
    __tablename__ = "llm_configurations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String(64), nullable=False)
    model = Column(String(128), nullable=False)
    encrypted_api_key = Column(Text, nullable=True)
    base_url = Column(String(1024), nullable=True)
    deployment = Column(String(128), nullable=True)
    api_version = Column(String(64), nullable=True)
    temperature = Column(String(32), default="0.2")
    max_tokens = Column(Integer, default=2000)
    timeout_seconds = Column(Integer, default=60)
    is_default = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionSetting(Base):
    __tablename__ = "execution_settings"
    key = Column(String(128), primary_key=True)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


# Engine and Session initialization
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30} if "sqlite" in settings.DATABASE_URL else {},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


MIGRATION_COLUMNS = {
    "description": "TEXT",
    "preconditions_json": "TEXT",
    "test_data_json": "TEXT",
    "assumptions_json": "TEXT",
}

SCRIPT_MIGRATION_COLUMNS = {"approval_status": "VARCHAR(32) DEFAULT 'MANUAL_REVIEW'", "tags_json": "TEXT", "current_version_id": "INTEGER"}
BUG_MIGRATION_COLUMNS = {"proposal_version": "INTEGER DEFAULT 1", "approval_actor": "VARCHAR(128)", "approval_reason": "TEXT", "approved_at": "DATETIME",
                         "proposal_description":"TEXT", "reproduction_steps":"TEXT", "business_impact":"TEXT", "expected_text":"TEXT", "actual_text":"TEXT"}
QUALITY_EVAL_MIGRATION_COLUMNS = {
    "duration_ms": "INTEGER",
    "token_usage_json": "TEXT",
    "reevaluation_reason": "VARCHAR(256)",
}


def migrate_sqlite_schema(target_engine=None):
    """
    Safely and idempotently migrate SQLite schema for test_cases table.
    Inspects columns via PRAGMA table_info and adds any missing columns.
    Preserves all existing data, columns, and records.
    """
    eng = target_engine or engine
    # SQLite-specific migration inspection
    if "sqlite" not in str(eng.url):
        return

    with eng.connect() as conn:
        # Check if test_cases table exists before querying PRAGMA
        check_table = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='test_cases'")
        ).fetchone()
        if not check_table:
            return

        result = conn.execute(text("PRAGMA table_info(test_cases)"))
        existing_cols = {row[1] for row in result.fetchall()}

        for col_name, col_type in MIGRATION_COLUMNS.items():
            if col_name not in existing_cols:
                conn.execute(text(f"ALTER TABLE test_cases ADD COLUMN {col_name} {col_type}"))
                logger.info(f"Migrated test_cases table: added missing column '{col_name}' ({col_type})")
        script_exists = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='generated_scripts'")).fetchone()
        if script_exists:
            script_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(generated_scripts)")).fetchall()}
            for col_name, col_type in SCRIPT_MIGRATION_COLUMNS.items():
                if col_name not in script_cols:
                    conn.execute(text(f"ALTER TABLE generated_scripts ADD COLUMN {col_name} {col_type}"))
        result_exists = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='test_execution_results'")).fetchone()
        if result_exists:
            result_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(test_execution_results)"))}
            if "script_version_id" not in result_cols:
                conn.execute(text("ALTER TABLE test_execution_results ADD COLUMN script_version_id INTEGER"))
        run_exists = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='execution_runs'")).fetchone()
        if run_exists:
            run_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(execution_runs)")).fetchall()}
            if "selected_cases" not in run_cols:
                conn.execute(text("ALTER TABLE execution_runs ADD COLUMN selected_cases INTEGER"))
        bug_exists = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='bug_mappings'")).fetchone()
        if bug_exists:
            bug_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(bug_mappings)")).fetchall()}
            for col_name, col_type in BUG_MIGRATION_COLUMNS.items():
                if col_name not in bug_cols:
                    conn.execute(text(f"ALTER TABLE bug_mappings ADD COLUMN {col_name} {col_type}"))
        qe_exists = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='script_quality_evaluations'")).fetchone()
        if qe_exists:
            qe_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(script_quality_evaluations)")).fetchall()}
            for col_name, col_type in QUALITY_EVAL_MIGRATION_COLUMNS.items():
                if col_name not in qe_cols:
                    conn.execute(text(f"ALTER TABLE script_quality_evaluations ADD COLUMN {col_name} {col_type}"))
        # Protect append-only evidence even when changes bypass SQLAlchemy ORM.
        for table in ("script_versions", "script_version_approvals", "script_version_validations", "recovered_script_sources"):
            exists = conn.execute(text("SELECT 1 FROM sqlite_master WHERE type='table' AND name=:name"), {"name": table}).fetchone()
            if exists:
                for operation in ("UPDATE", "DELETE"):
                    trigger = f"immutable_{table}_{operation.lower()}"
                    conn.execute(text(f"CREATE TRIGGER IF NOT EXISTS {trigger} BEFORE {operation} ON {table} BEGIN SELECT RAISE(ABORT, 'version history is immutable'); END"))
        eval_exists = conn.execute(text("SELECT 1 FROM sqlite_master WHERE type='table' AND name='script_quality_evaluations'")).fetchone()
        if eval_exists:
            for operation in ("UPDATE", "DELETE"):
                trigger = f"append_only_script_quality_evaluations_{operation.lower()}"
                conn.execute(text(f"CREATE TRIGGER IF NOT EXISTS {trigger} BEFORE {operation} ON script_quality_evaluations BEGIN SELECT RAISE(ABORT, 'quality evaluations are immutable'); END"))
        conn.commit()


def init_db(target_engine=None):
    """
    Initialize database schema safely.
    Creates missing tables and performs safe, repeatable column migrations.
    """
    eng = target_engine or engine
    Base.metadata.create_all(bind=eng)
    migrate_sqlite_schema(eng)
    # Capture current source only; legacy approvals and execution results do
    # not establish which historical bytes were reviewed or executed.
    from agent.services.script_versions import migrate_baselines
    with sessionmaker(bind=eng)() as db:
        with db.begin():
            migrate_baselines(db)


def mark_interrupted_runs(target_engine=None):
    """Mark abandoned work and notify once; never silently restart browser execution."""
    eng = target_engine or engine
    with sessionmaker(bind=eng)() as db:
        with db.begin():
            interrupted=db.query(ExecutionRun).filter(ExecutionRun.status.in_(['Running','Queued'])).all()
            for run in interrupted:
                previous=run.status
                run.status='Infrastructure Error';run.error_message='Worker interrupted by application restart';run.ended_at=datetime.now(timezone.utc)
                db.add(Notification(event_type='EXECUTION_INTERRUPTED',severity='error',title='Execution interrupted',
                    message=f'Run {run.id} was {previous.lower()} when the application restarted. Review before rerunning.',
                    story_id=run.story_id,execution_run_id=run.id))


def get_db():
    """Dependency helper for database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def log_audit(session: Session, stage: str, status: str, message: str, work_item_id: Optional[int] = None):
    """Write an entry to the audit log table."""
    try:
        log_entry = AuditLog(
            work_item_id=work_item_id,
            stage=stage,
            status=status,
            message=message,
        )
        session.add(log_entry)
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Warning: Failed to write audit log: {e}")

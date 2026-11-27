from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, GeneratedScript, ScriptVersion
from agent.services.script_versions import snapshot_script, migrate_baselines, approve_current_version, authorized_version, replace_current_script, restore_script_version, record_current_validation, recover_backup_source
import pytest


@pytest.mark.parametrize(('source','reason'),[
    ("await page.request.post('/reset-demo');",'Shared demo reset'),
    ("const email = 'registered_user@test.com';",'Shared password-reset account'),
])
def test_unsafe_shared_demo_state_cannot_be_approved_or_executed_even_with_old_approval(source,reason):
    from agent.database import ScriptVersionApproval
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    script=GeneratedScript(story_id=1,test_case_id=1,file_path='fixture.ts',script_content=source,validation_status='VALIDATED',approval_status='MANUAL_REVIEW')
    db.add(script);version,_=snapshot_script(db,script,source,'fixture',validation_status='VALIDATED')
    with pytest.raises(ValueError,match=reason):
        approve_current_version(db,script,version.id,version.content_hash,'fixture-human')
    db.add(ScriptVersionApproval(version_id=version.id,content_hash=version.content_hash,decision='APPROVED',actor='old-fixture'))
    script.approval_status='APPROVED';db.flush()
    assert authorized_version(db,script,source) is None
    db.close()


def test_snapshots_deduplicate_preserve_history_and_invalidate_approval():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts",
                             script_content="one", validation_status="VALIDATED",
                             approval_status="APPROVED")
    db.add(script)
    first, created = snapshot_script(db, script, "one", "baseline")
    assert created and first.version_number == 1
    same, created = snapshot_script(db, script, "one", "repeat")
    assert not created and same.id == first.id
    second, created = snapshot_script(db, script, "two", "regeneration")
    assert created and second.version_number == 2
    assert script.approval_status == "MANUAL_REVIEW"
    db.commit()
    assert [v.content for v in db.query(ScriptVersion).order_by(ScriptVersion.version_number)] == ["one", "two"]
    db.close()


def test_baseline_migration_is_idempotent_and_preserves_approval():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="source", validation_status="VALIDATED", approval_status="APPROVED")
    db.add(script)
    db.flush()
    assert migrate_baselines(db) == 1
    db.flush()
    assert migrate_baselines(db) == 0
    assert script.approval_status == "APPROVED"
    baseline = db.get(ScriptVersion, script.current_version_id)
    assert baseline.content == "source"
    assert baseline.validation_status == "PENDING"
    with pytest.raises(ValueError):
        approve_current_version(db, script, baseline.id, baseline.content_hash, "operator")
    db.close()


def test_approval_rejects_stale_or_modified_source():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="first", validation_status="VALIDATED", approval_status="MANUAL_REVIEW")
    db.add(script)
    first, _ = snapshot_script(db, script, "first", "baseline")
    approve_current_version(db, script, first.id, first.content_hash, "operator")
    script.script_content = "second"
    second, _ = snapshot_script(db, script, "second", "update")
    with pytest.raises(ValueError):
        approve_current_version(db, script, first.id, first.content_hash, "operator")
    script.script_content = "tampered"
    with pytest.raises(ValueError):
        approve_current_version(db, script, second.id, second.content_hash, "operator")
    db.close()


def test_snapshot_transaction_rollback_preserves_previous_version():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="one", validation_status="VALIDATED", approval_status="MANUAL_REVIEW")
    db.add(script)
    first, _ = snapshot_script(db, script, "one", "baseline")
    first_id = first.id
    db.commit()
    script.script_content = "two"
    snapshot_script(db, script, "two", "failed change")
    db.rollback()
    assert script.current_version_id == first_id
    assert script.script_content == "one"
    assert db.query(ScriptVersion).count() == 1
    db.close()


def test_execution_authorization_requires_approved_exact_disk_content():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="source", validation_status="VALIDATED", approval_status="APPROVED")
    db.add(script)
    version, _ = snapshot_script(db, script, "source", "baseline")
    assert authorized_version(db, script, "source") is None
    approve_current_version(db, script, version.id, version.content_hash, "operator")
    assert authorized_version(db, script, "source").id == version.id
    assert authorized_version(db, script, "modified on disk") is None
    script.script_content = "modified in database"
    assert authorized_version(db, script, "source") is None
    db.close()


def test_version_linkage_is_nullable_for_historical_results():
    from agent.database import TestExecutionResult
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    result = TestExecutionResult(execution_run_id=1, status="Passed")
    db.add(result)
    db.commit()
    assert db.get(TestExecutionResult, result.id).script_version_id is None
    db.close()


def test_init_db_migrates_existing_source_only_once(tmp_path):
    from agent.database import init_db
    engine = create_engine(f"sqlite:///{tmp_path / 'legacy.db'}")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="legacy", validation_status="VALIDATED", approval_status="APPROVED")
    db.add(script)
    db.commit()
    script_id = script.id
    db.close()
    init_db(engine)
    init_db(engine)
    db = sessionmaker(bind=engine)()
    script = db.get(GeneratedScript, script_id)
    assert db.query(ScriptVersion).count() == 1
    assert db.get(ScriptVersion, script.current_version_id).content == "legacy"
    assert authorized_version(db, script, "legacy") is None
    db.close()


def test_snapshot_cannot_be_modified_or_deleted():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="source", validation_status="VALIDATED")
    db.add(script)
    version, _ = snapshot_script(db, script, "source", "baseline")
    db.commit()
    version.content = "tampered"
    with pytest.raises(ValueError, match="immutable"):
        db.flush()
    db.rollback()
    version = db.get(ScriptVersion, version.id)
    db.delete(version)
    with pytest.raises(ValueError, match="immutable"):
        db.flush()
    db.rollback()
    db.close()


def test_version_approval_and_validation_evidence_cannot_be_edited():
    from agent.database import ScriptVersionApproval, ScriptVersionValidation
    engine = create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    approval = ScriptVersionApproval(version_id=1, content_hash='hash', decision='APPROVED', actor='fixture')
    validation = ScriptVersionValidation(version_id=1, content_hash='hash', status='VALIDATED', evidence='fixture')
    db.add_all([approval, validation]); db.commit()
    approval.actor = 'altered'
    with pytest.raises(ValueError, match='immutable'):
        db.flush()
    db.rollback()
    validation = db.get(ScriptVersionValidation, validation.id)
    db.delete(validation)
    with pytest.raises(ValueError, match='immutable'):
        db.flush()
    db.rollback(); db.close()


def test_concurrent_regeneration_serializes_version_numbers(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    engine = create_engine(f"sqlite:///{tmp_path / 'concurrent.db'}", connect_args={"timeout": 10})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=1, test_case_id=1, file_path="test.ts", script_content="base", validation_status="VALIDATED")
        db.add(script)
        first, _ = snapshot_script(db, script, "base", "baseline")
        script_id = script.id
    barrier = Barrier(2)
    def worker(content):
        with sessions.begin() as db:
            script = db.get(GeneratedScript, script_id)
            barrier.wait(timeout=5)
            version, _ = snapshot_script(db, script, content, "concurrent")
            return version.version_number
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(worker, ["first", "second"]))
    assert sorted(results) == [2, 3]
    with sessions() as db:
        assert db.query(ScriptVersion).filter_by(script_id=script_id).count() == 3


def test_generator_preserves_old_artifact_and_deduplicates(tmp_path):
    from agent.services.framework_detector import PlaywrightFrameworkDetector
    from agent.services.playwright_generator import PlaywrightCodeGenerator
    generator = PlaywrightCodeGenerator(PlaywrightFrameworkDetector(str(tmp_path)))
    story = {"id": 8001, "title": "Example"}
    case = {"id": 9001, "title": "Example case"}
    first = generator.generate_test_script(story, case, [{"action": "Click A", "expected_result": "A"}])
    second = generator.generate_test_script(story, case, [{"action": "Click B", "expected_result": "B"}])
    assert first["file_path"] != second["file_path"]
    from pathlib import Path
    assert Path(first["file_path"]).read_text(encoding="utf-8") == first["script_content"]
    repeat = generator.generate_test_script(story, case, [{"action": "Click B", "expected_result": "B"}])
    assert repeat["file_path"] == second["file_path"]


def test_replace_current_script_preserves_source_and_rollback(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'replacement.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=1, test_case_id=1, file_path="old.ts", script_content="old", validation_status="VALIDATED", approval_status="APPROVED")
        db.add(script); db.flush(); script_id = script.id
    with sessions.begin() as db:
        script, version, created = replace_current_script(db, script_id, "new", "new.ts", "VALIDATED", None, "review")
        assert created and script.approval_status == "MANUAL_REVIEW"
    with sessions() as db:
        assert [v.content for v in db.query(ScriptVersion).order_by(ScriptVersion.version_number)] == ["old", "new"]
        replace_current_script(db, script_id, "aborted", "aborted.ts", "FAILED", "error", "test")
        db.rollback()
        assert db.get(GeneratedScript, script_id).script_content == "new"
        assert db.query(ScriptVersion).count() == 2


def test_concurrent_replacement_keeps_both_versions_and_current_source(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    engine = create_engine(f"sqlite:///{tmp_path / 'replacement_concurrent.db'}", connect_args={"timeout": 10})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=1, test_case_id=1, file_path="old.ts", script_content="old", validation_status="VALIDATED", approval_status="APPROVED")
        db.add(script); db.flush(); script_id = script.id
    barrier = Barrier(2)
    def worker(content):
        with sessions.begin() as db:
            db.get(GeneratedScript, script_id)
            barrier.wait(timeout=5)
            script, version, created = replace_current_script(db, script_id, content, content + ".ts", "VALIDATED", None, "concurrent")
            return version.version_number
    with ThreadPoolExecutor(max_workers=2) as pool:
        versions = list(pool.map(worker, ["first", "second"]))
    assert sorted(versions) == [2, 3]
    with sessions() as db:
        script = db.get(GeneratedScript, script_id)
        versions = db.query(ScriptVersion).filter_by(script_id=script_id).order_by(ScriptVersion.version_number).all()
        assert versions[0].content == "old"
        assert {v.content for v in versions[1:]} == {"first", "second"}
        assert script.current_version_id == versions[-1].id
        assert script.script_content == versions[-1].content
        assert script.approval_status == "MANUAL_REVIEW"


def test_restore_historical_version_is_audited_and_requires_new_review(tmp_path):
    from agent.database import AuditLog
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=1, test_case_id=1, file_path=str(tmp_path / "current.ts"), script_content="old", validation_status="VALIDATED", approval_status="MANUAL_REVIEW")
    db.add(script)
    original, _ = snapshot_script(db, script, "old", "initial")
    replace_current_script(db, script.id, "new", str(tmp_path / "new.ts"), "VALIDATED", None, "new")
    restored, current, created = restore_script_version(db, script.id, original.id, "reviewer", "recover", tmp_path)
    assert created and current.version_number == 3 and current.content == "old"
    assert restored.validation_status == "PENDING" and restored.approval_status == "MANUAL_REVIEW"
    assert db.query(AuditLog).filter_by(stage="SCRIPT_RESTORE").count() == 1
    assert db.query(ScriptVersion).count() == 3
    with pytest.raises(ValueError, match="stale or modified"):
        record_current_validation(db, restored, current.id, current.content_hash, "tampered", True, None)
    record_current_validation(db, restored, current.id, current.content_hash, "old", True, "isolated test")
    assert restored.validation_status == "VALIDATED" and restored.approval_status == "MANUAL_REVIEW"
    assert authorized_version(db, restored, "old") is None
    approve_current_version(db, restored, current.id, current.content_hash, "reviewer")
    assert authorized_version(db, restored, "old").id == current.id
    db.close()


def test_backup_recovery_requires_matching_identity_and_preserves_current():
    from agent.database import RecoveredScriptSource
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    script = GeneratedScript(story_id=36, test_case_id=100, file_path='test.ts', script_content='current', validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
    db.add(script); db.flush()
    with pytest.raises(ValueError, match='identity'):
        recover_backup_source(db, script.id, 36, 101, 'old', 'backup')
    recovered = recover_backup_source(db, script.id, 36, 100, 'old', 'backup')
    assert recover_backup_source(db, script.id, 36, 100, 'old', 'backup').id == recovered.id
    assert recover_backup_source(db, script.id, 36, 100, 'current', 'backup') is None
    assert script.script_content == 'current' and script.current_version_id is None
    assert db.query(RecoveredScriptSource).count() == 1
    db.close()


def test_backup_recovery_import_is_atomic_and_idempotent(tmp_path):
    import sqlite3
    from scripts.recover_script_sources import main
    from agent.database import RecoveredScriptSource
    backup = tmp_path / 'backup.db'
    source = sqlite3.connect(str(backup))
    source.execute('create table generated_scripts(id integer, story_id integer, test_case_id integer, script_content text)')
    source.execute('insert into generated_scripts values(1, 36, 100, ?)', ('earlier',))
    source.commit(); source.close()
    engine = create_engine(f"sqlite:///{tmp_path / 'target.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(GeneratedScript(id=1, story_id=36, test_case_id=100, file_path='test.ts', script_content='current', validation_status='VALIDATED', approval_status='MANUAL_REVIEW'))
    main(backup, session_factory=sessions, story_ids={36})
    main(backup, session_factory=sessions, story_ids={36})
    with sessions() as db:
        recovered = db.query(RecoveredScriptSource).one()
        assert recovered.content == 'earlier' and recovered.provenance.startswith('sqlite-backup-sha256:')
        assert db.get(GeneratedScript, 1).script_content == 'current'


def test_stale_session_cannot_approve_replaced_version(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'stale.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=1, test_case_id=1, file_path='one.ts', script_content='one', validation_status='VALIDATED', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, 'one', 'initial')
        script_id, old_id, old_hash = script.id, version.id, version.content_hash
    stale = sessions(); stale_script = stale.get(GeneratedScript, script_id)
    with sessions.begin() as fresh:
        replace_current_script(fresh, script_id, 'two', 'two.ts', 'VALIDATED', None, 'replacement')
    with pytest.raises(ValueError, match='no longer current'):
        approve_current_version(stale, stale_script, old_id, old_hash, 'operator')
    stale.rollback(); stale.close()
    with sessions() as db:
        assert db.get(GeneratedScript, script_id).approval_status == 'MANUAL_REVIEW'


def test_stale_session_cannot_validate_replaced_version(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'stale_validation.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=1, test_case_id=1, file_path='one.ts', script_content='one', validation_status='PENDING', approval_status='MANUAL_REVIEW')
        db.add(script); version, _ = snapshot_script(db, script, 'one', 'initial')
        script_id, old_id, old_hash = script.id, version.id, version.content_hash
    stale = sessions(); stale_script = stale.get(GeneratedScript, script_id)
    with sessions.begin() as fresh:
        replace_current_script(fresh, script_id, 'two', 'two.ts', 'PENDING', None, 'replacement')
    with pytest.raises(ValueError, match='stale or modified'):
        record_current_validation(stale, stale_script, old_id, old_hash, 'one', True, 'outdated')
    stale.rollback(); stale.close()
    with sessions() as db:
        assert db.get(GeneratedScript, script_id).validation_status == 'PENDING'

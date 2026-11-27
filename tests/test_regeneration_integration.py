from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, GeneratedScript, ScriptVersion, ScriptVersionValidation, TestCase, UserStory
from agent.services.framework_detector import PlaywrightFrameworkDetector
from agent.services.playwright_generator import PlaywrightCodeGenerator
from scripts import regenerate_context_scripts as regeneration


def test_regeneration_preserves_identity_and_rolls_back_database_on_failure(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'qa.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=42, title='Fixture story'))
        case = TestCase(story_id=42, ado_test_case_id=79, title='Fixture case', steps_json='[]')
        db.add(case); db.flush()
        db.add(GeneratedScript(id=123, story_id=42, test_case_id=case.id, file_path='original.ts',
                               script_content='original source', validation_status='VALIDATED', approval_status='APPROVED'))
    generator = PlaywrightCodeGenerator(PlaywrightFrameworkDetector(str(tmp_path / 'automation')))
    monkeypatch.setattr(regeneration, 'SessionLocal', sessions)
    monkeypatch.setattr(regeneration, 'PlaywrightCodeGenerator', lambda: generator)
    monkeypatch.setattr(regeneration.TypeScriptValidator, 'validate_script', lambda path: {'valid': True, 'status': 'passed', 'errors': None, 'evidence': {'typescript_compilation': 'passed'}})
    regeneration.main(42, {79})
    with sessions() as db:
        script = db.get(GeneratedScript, 123)
        assert script.test_case_id == 1 and script.story_id == 42
        assert script.approval_status == 'MANUAL_REVIEW'
        versions = db.query(ScriptVersion).filter_by(script_id=123).order_by(ScriptVersion.version_number).all()
        assert len(versions) == 2 and versions[0].content == 'original source'
        assert versions[1].content == script.script_content and Path(script.file_path).is_file()
        assert 'typescript_compilation' in versions[1].validation_evidence
        assert script.validation_errors is None
        current_content, current_version = script.script_content, script.current_version_id
    original_generator = generator.generate_test_script
    def fail_after_artifact(*args, **kwargs):
        original_generator(*args, **kwargs)
        raise RuntimeError('simulated generation failure')
    monkeypatch.setattr(generator, 'generate_test_script', fail_after_artifact)
    with pytest.raises(RuntimeError, match='simulated'):
        regeneration.main(42, {79})
    with sessions() as db:
        script = db.get(GeneratedScript, 123)
        assert script.current_version_id == current_version and script.script_content == current_content
        assert db.query(ScriptVersion).filter_by(script_id=123).count() == 2


def test_same_source_revalidation_adds_evidence_without_duplicate_version(tmp_path):
    from agent.services.script_versions import replace_current_script, snapshot_script
    engine = create_engine(f"sqlite:///{tmp_path / 'same.db'}")
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        script = GeneratedScript(story_id=42, test_case_id=1, file_path='old.ts', script_content='source', validation_status='VALIDATED', approval_status='APPROVED')
        db.add(script); version, _ = snapshot_script(db, script, 'source', 'baseline'); script_id = script.id
    with sessions.begin() as db:
        script, version, created = replace_current_script(db, script_id, 'source', 'same.ts', 'FAILED', 'compiler error', 'repeat')
        assert not created and script.approval_status == 'MANUAL_REVIEW'
    with sessions() as db:
        assert db.query(ScriptVersion).count() == 1
        assert db.query(ScriptVersionValidation).one().status == 'FAILED'


def test_manual_review_only_never_applies_policy_or_queues(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'manual.db'}")
    Base.metadata.create_all(engine); sessions = sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(UserStory(work_item_id=42, title='Fixture story'))
        case = TestCase(story_id=42, ado_test_case_id=79, title='Fixture case', steps_json='[]')
        db.add(case); db.flush()
        db.add(GeneratedScript(id=123, story_id=42, test_case_id=case.id, file_path='old.ts',
                               script_content='old source', validation_status='VALIDATED', approval_status='APPROVED'))
    generator = PlaywrightCodeGenerator(PlaywrightFrameworkDetector(str(tmp_path / 'automation')))
    monkeypatch.setattr(regeneration, 'SessionLocal', sessions)
    monkeypatch.setattr(regeneration, 'PlaywrightCodeGenerator', lambda: generator)
    monkeypatch.setattr(regeneration.TypeScriptValidator, 'validate_script', lambda path: {'valid':True, 'status':'passed', 'errors':None, 'evidence':{}})
    def forbidden(*args, **kwargs): raise AssertionError('Manual review must not invoke policy or execution')
    monkeypatch.setattr(regeneration, 'apply_configured_policy', forbidden)
    monkeypatch.setattr(regeneration.PlaywrightExecutionService, 'queue', forbidden)
    regeneration.main(42, {79}, manual_review_only=True)
    with sessions() as db:
        assert db.get(GeneratedScript, 123).approval_status == 'MANUAL_REVIEW'

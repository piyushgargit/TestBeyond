from unittest.mock import Mock
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.azure_devops.test_cases import create_test_case, link_test_case_to_story
from agent.database import Base, TestCase as CaseRecord, UserStory
from agent.services import orchestrator


def test_external_test_case_creation_and_linking_fail_before_client_calls():
    client=Mock()
    with pytest.raises(PermissionError):create_test_case('Unapproved',[],client=client)
    with pytest.raises(PermissionError):link_test_case_to_story(42,79,client=client)
    client.request.assert_not_called()


def test_unapproved_code_review_does_not_create_cases_or_change_story(monkeypatch):
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    db.add(UserStory(work_item_id=42,title='Existing',ac_hash='old',current_stage='AUTOMATION_READY'));db.commit()
    monkeypatch.setattr(orchestrator,'get_user_story',lambda _: {'id':42,'title':'Changed','acceptance_criteria':'new'})
    generate=Mock();create=Mock();monkeypatch.setattr(orchestrator,'generate_story_test_cases',generate);monkeypatch.setattr(orchestrator,'create_test_case',create)
    result=orchestrator.WorkflowOrchestrator(db).handle_code_review(42)
    assert result['status']=='MANUAL_REVIEW_REQUIRED'
    assert db.get(UserStory,42).title=='Existing' and db.query(CaseRecord).count()==0
    generate.assert_not_called();create.assert_not_called()
    db.close()

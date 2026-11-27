from types import SimpleNamespace
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, ExecutionRun, TestCase as CaseRecord, TestExecutionResult as Result
from agent.services.execution_explanations import build_explanation, persist_execution_explanation


def test_provider_can_order_only_recorded_fact_sentences():
    summary={'available':True,'explanation':'One test passed.','recommendation':'Human review required.'}
    provider=SimpleNamespace(generate_json=lambda *args,**kwargs:{'order':['recommendation','counts'],'invented':'1000 bugs'})
    result=build_explanation(summary,provider)
    assert result['source']=='llm-assisted ordering of recorded facts'
    assert result['text']=='Human review required.\nOne test passed.' and '1000' not in result['text']
    invalid=SimpleNamespace(generate_json=lambda *args,**kwargs:{'order':['invented']})
    assert build_explanation(summary,invalid)['source']=='deterministic'


def test_explanation_is_persisted_with_snapshot_of_actual_coverage():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add(CaseRecord(id=1,story_id=42,title='Fixture',steps_json='[]'))
        db.add(ExecutionRun(id=1,run_key='fixture',story_id=42,execution_type='STORY',status='Passed'))
        db.add(Result(execution_run_id=1,test_case_id=1,script_version_id=10,status='Passed'))
    with sessions() as db:
        record=persist_execution_explanation(db,1)
        assert record.source=='deterministic' and '1 of 1 tracked cases' in record.explanation
        db.add(CaseRecord(id=2,story_id=42,title='Later case',steps_json='[]'));db.commit()
        assert persist_execution_explanation(db,1).id==record.id
        assert '1 of 1 tracked cases' in persist_execution_explanation(db,1).explanation


def test_provider_orders_extended_grounded_sections_without_inventing_facts():
    summary={
        'available':True,
        'explanation':'2 results recorded.',
        'failure_summary':'Failure classification: 1 application defect(s).',
        'comparison_summary':'Compared with Run #1: 1 newly failed.',
        'risks_summary':'Remaining risks: 1 test(s) failed.',
        'recommendation':'Do not recommend sign-off.',
    }
    provider=SimpleNamespace(generate_json=lambda *args,**kwargs:{'order':['recommendation','risks','failures','comparison','counts']})
    result=build_explanation(summary,provider)
    assert result['source']=='llm-assisted ordering of recorded facts'
    assert result['text'].startswith('Do not recommend sign-off.')
    assert '1 application defect(s)' in result['text']
    assert 'Compared with Run #1' in result['text']

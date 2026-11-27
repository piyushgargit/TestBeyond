from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, BugMapping, ExecutionRun, FailureAnalysis, TestCase as CaseRecord, TestExecutionResult as Result, UserStory
from agent.services import execution_reporting


def test_summary_counts_only_actual_executions_and_marks_selection_unknown(monkeypatch):
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    db.add(UserStory(work_item_id=42,title='Checkout'))
    db.add_all([CaseRecord(id=1,story_id=42,title='Pass',steps_json='[]'),
                CaseRecord(id=2,story_id=42,title='Skip',steps_json='[]'),
                CaseRecord(id=3,story_id=42,title='Unexecuted',steps_json='[]')])
    run=ExecutionRun(id=1,run_key='fixture',story_id=42,execution_type='STORY',status='Passed');db.add(run)
    db.add_all([Result(execution_run_id=1,test_case_id=1,script_version_id=10,status='Passed'),Result(execution_run_id=1,test_case_id=2,script_version_id=11,status='Skipped')]);db.commit()
    summary=execution_reporting.summarize_execution(db,run)
    assert summary['applicable_cases']==3 and summary['executed_cases']==1 and summary['unexecuted_cases']==2
    assert summary['coverage_percent']==33.33 and summary['selected_cases'] is None
    assert summary['passed_tests']==1 and summary['skipped_tests']==1
    assert 'Do not recommend' in summary['recommendation'] and summary['explanation_source']=='deterministic'
    db.close()


def test_regression_summary_uses_only_explicit_application_scope(monkeypatch):
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    db.add_all([CaseRecord(id=1,story_id=42,title='Included',steps_json='[]'),CaseRecord(id=2,story_id=999,title='Unrelated',steps_json='[]')])
    run=ExecutionRun(id=1,run_key='regression',execution_type='REGRESSION',status='Passed');db.add(run)
    db.add(Result(execution_run_id=1,test_case_id=1,script_version_id=10,status='Passed'));db.commit()
    monkeypatch.setattr(execution_reporting,'load_application_context',lambda:{'regression_story_ids':[42]})
    summary=execution_reporting.summarize_execution(db,run)
    assert summary['applicable_cases']==1 and summary['coverage_percent']==100
    assert [module['story_id'] for module in summary['modules']]==[42]
    monkeypatch.setattr(execution_reporting,'load_application_context',lambda:{})
    assert execution_reporting.summarize_execution(db,run)['available'] is False
    db.close()


def test_historical_unlinked_results_do_not_claim_case_coverage():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    db.add(CaseRecord(id=1,story_id=42,title='Case',steps_json='[]'))
    run=ExecutionRun(id=1,run_key='legacy',story_id=42,execution_type='STORY',status='Passed');db.add(run)
    db.add_all([Result(execution_run_id=1,test_case_id=1,status='Passed'),Result(execution_run_id=1,test_case_id=1,status='Passed')]);db.commit()
    summary=execution_reporting.summarize_execution(db,run)
    assert summary['passed_tests']==2 and summary['executed_cases']==0
    assert summary['unverified_mapping_results']==2 and summary['coverage_percent'] is None
    assert summary['verified_coverage_percent']==0 and summary['unexecuted_cases'] is None


def test_summary_includes_pass_rate_failure_breakdown_comparison_and_risks():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);db=sessionmaker(bind=engine)()
    db.add(UserStory(work_item_id=43,title='Coupons'))
    db.add_all([CaseRecord(id=1,ado_test_case_id=83,story_id=43,title='Valid SAVE10',steps_json='[]'),
                CaseRecord(id=2,ado_test_case_id=84,story_id=43,title='Min threshold',steps_json='[]')])
    run1=ExecutionRun(id=1,run_key='r1',story_id=43,execution_type='STORY',status='Passed',duration_ms=1200)
    run2=ExecutionRun(id=2,run_key='r2',story_id=43,execution_type='STORY',status='Failed',duration_ms=1500,selected_cases=2)
    db.add_all([run1,run2])
    db.add_all([Result(id=1,execution_run_id=1,test_case_id=1,script_version_id=10,status='Passed'),
                Result(id=2,execution_run_id=1,test_case_id=2,script_version_id=11,status='Passed'),
                Result(id=3,execution_run_id=2,test_case_id=1,script_version_id=10,status='Passed'),
                Result(id=4,execution_run_id=2,test_case_id=2,script_version_id=11,status='Failed')])
    db.add(FailureAnalysis(result_id=4,category='Application defect',summary='Discount mismatch'))
    db.add(BugMapping(fingerprint='fp-1',story_id=43,execution_run_id=2,result_id=4,status='PENDING_APPROVAL'))
    db.commit()
    summary=execution_reporting.summarize_execution(db,run2)
    assert summary['selected_cases']==2 and summary['pass_rate']==50.0 and summary['duration_ms']==1500
    assert summary['failure_breakdown']['application_defects']==1
    assert summary['pending_defect_proposals']==1
    assert summary['release_readiness']=='HOLD_FOR_REVIEW'
    assert summary['comparison']['previous_run_id']==1
    assert [x['ado_test_case_id'] for x in summary['comparison']['newly_failed']]==[84]
    assert any('defect proposal' in risk for risk in summary['remaining_risks'])
    db.close()

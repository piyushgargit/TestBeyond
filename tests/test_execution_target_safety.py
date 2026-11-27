import pytest
from agent.services.execution import validate_execution_target


@pytest.mark.parametrize('url,environment,trusted', [
    ('http://127.0.0.1:5001', 'production', ''),
    ('http://127.0.0.1:5001', 'production-east', ''),
    ('http://127.0.0.1:5001', 'unapproved', ''),
    ('https://production.example.com', 'qa', ''),
    ('https://production.example.com', 'qa', 'https://production.example.com'),
    ('https://localhost.evil.example', 'qa', ''),
    ('http://user:password@127.0.0.1:5001', 'qa', ''),
    ('http://127.0.0.1:5001?secret=value', 'qa', ''),
    ('https://test.example.com/other', 'qa', 'https://test.example.com/approved'),
])
def test_unapproved_targets_fail_closed(url, environment, trusted):
    assert validate_execution_target(url, environment, trusted)


def test_local_and_explicitly_trusted_test_urls_are_allowed():
    assert validate_execution_target('http://127.0.0.1:5001', 'local-demo') is None
    assert validate_execution_target('https://test.example.com/approved/', 'qa', 'https://test.example.com/approved') is None


def test_cancel_only_changes_queued_runs_and_worker_does_not_restart_them(tmp_path, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from agent.database import Base, ExecutionRun
    from agent.services import execution
    engine=create_engine('sqlite:///'+(tmp_path/'runs.db').as_posix()); Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add_all([ExecutionRun(id=1,run_key='queued',execution_type='STORY',status='Queued'),
                    ExecutionRun(id=2,run_key='running',execution_type='STORY',status='Running')])
    monkeypatch.setattr(execution,'SessionLocal',sessions)
    service=execution.PlaywrightExecutionService()
    assert service.cancel(1) is True
    assert service.cancel(2) is False
    service._run(1,[])
    with sessions() as db:
        assert db.get(ExecutionRun,1).status=='Cancelled'
        assert db.get(ExecutionRun,2).status=='Running'

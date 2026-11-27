from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, ExecutionRun, Notification, mark_interrupted_runs


def test_restart_marks_running_and_queued_once_without_restarting_them():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine);sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add_all([ExecutionRun(id=1,run_key='running',execution_type='STORY',status='Running'),
                    ExecutionRun(id=2,run_key='queued',execution_type='STORY',status='Queued'),
                    ExecutionRun(id=3,run_key='done',execution_type='STORY',status='Passed')])
    mark_interrupted_runs(engine);mark_interrupted_runs(engine)
    with sessions() as db:
        assert db.get(ExecutionRun,1).status=='Infrastructure Error'
        assert db.get(ExecutionRun,2).status=='Infrastructure Error'
        assert db.get(ExecutionRun,3).status=='Passed'
        notices=db.query(Notification).filter_by(event_type='EXECUTION_INTERRUPTED').all()
        assert len(notices)==2 and all(notice.read_at is None for notice in notices)

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.database import Base, Notification
from agent.web import dashboard


def test_unread_count_includes_notifications_beyond_feed_limit_and_read_is_idempotent(tmp_path,monkeypatch):
    engine=create_engine('sqlite:///'+(tmp_path/'notifications.db').as_posix());Base.metadata.create_all(engine)
    sessions=sessionmaker(bind=engine)
    with sessions.begin() as db:
        db.add_all([Notification(event_type='FIXTURE',title=f'Event {i}',message='Recorded') for i in range(205)])
    monkeypatch.setattr(dashboard,'SessionLocal',sessions)
    app=Flask(__name__);app.register_blueprint(dashboard.dashboard_bp);client=app.test_client()
    assert len(client.get('/api/dashboard/notifications').json)==200
    assert client.get('/api/dashboard/notifications/unread-count').json['unread']==205
    assert client.post('/api/dashboard/notifications/1/read').status_code==200
    with sessions() as db:read_time=db.get(Notification,1).read_at
    assert client.post('/api/dashboard/notifications/1/read').status_code==200
    with sessions() as db:assert db.get(Notification,1).read_at==read_time
    assert client.get('/api/dashboard/notifications/unread-count').json['unread']==204

"""Prevent integration fixtures from mutating the developer's live database."""
import pytest
from sqlalchemy import create_engine


@pytest.fixture(autouse=True)
def isolate_legacy_integration_database(request, tmp_path, monkeypatch):
    if request.node.path.name not in {"test_webhook_and_orchestrator.py", "test_test_case_quality.py"}:
        yield
        return
    import agent.database as database
    from agent.config import settings
    # These legacy integration tests assert the deterministic baseline's
    # detailed fixture shape. Never send their synthetic stories to a live LLM.
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    monkeypatch.setattr(settings, "WEBHOOK_SECRET", settings.WEBHOOK_SECRET or "test-only-webhook-secret")
    original_engine = database.engine
    engine = create_engine(f"sqlite:///{(tmp_path / 'integration.db').as_posix()}", connect_args={"check_same_thread": False})
    monkeypatch.setattr(database, "engine", engine)
    database.SessionLocal.configure(bind=engine)
    try:
        yield
    finally:
        database.SessionLocal.configure(bind=original_engine)
        engine.dispose()

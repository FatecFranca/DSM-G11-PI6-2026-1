import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///./pytest_hortivision.db")
os.environ.setdefault("DB_CREATE_ALL", "true")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("UPLOAD_DIR", "test_uploads")
os.environ.setdefault("RABBITMQ_URL", "amqp://guest:guest@localhost/")


@pytest.fixture(autouse=True)
def senhas_rapidas(monkeypatch):
    """Evita dependência de bcrypt nos testes unitários."""
    monkeypatch.setattr("app.auth.hash_senha", lambda senha: f"hash::{senha}")
    monkeypatch.setattr(
        "app.auth.verificar_senha",
        lambda senha, hash_val: hash_val == f"hash::{senha}",
    )


@pytest.fixture
def published_messages():
    return []


@pytest.fixture
def client(monkeypatch, published_messages):
    async def mock_ai_status():
        return {
            "status": "ok",
            "model_ready": True,
        }

    async def mock_publish(payload):
        published_messages.append(payload)

    async def mock_broker_available():
        return True

    monkeypatch.setattr("app.routes.identify.get_ai_status", mock_ai_status)
    monkeypatch.setattr("app.routes.identify.publish_identification", mock_publish)
    monkeypatch.setattr("app.routes.identify.broker_available", mock_broker_available)
    monkeypatch.setattr("app.main.broker_available", mock_broker_available)

    from app.db import models  # noqa: F401
    from app.db.database import Base, engine
    from app.main import app

    Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    db_file = Path("pytest_hortivision.db")
    if db_file.exists():
        db_file.unlink(missing_ok=True)
    upload_dir = Path("test_uploads")
    if upload_dir.exists():
        for path in sorted(upload_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        upload_dir.rmdir()

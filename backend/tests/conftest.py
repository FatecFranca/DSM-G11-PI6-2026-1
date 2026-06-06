import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///./pytest_hortivision.db")
os.environ.setdefault("DB_CREATE_ALL", "true")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("UPLOAD_DIR", "test_uploads")


@pytest.fixture(autouse=True)
def senhas_rapidas(monkeypatch):
    """Evita dependência de bcrypt nos testes unitários."""
    monkeypatch.setattr("app.auth.hash_senha", lambda senha: f"hash::{senha}")
    monkeypatch.setattr(
        "app.auth.verificar_senha",
        lambda senha, hash_val: hash_val == f"hash::{senha}",
    )


@pytest.fixture
def client(monkeypatch):
    async def mock_classify(image_bytes: bytes, filename: str):
        return {
            "product_name": "Strawberry",
            "product_code": "3176",
            "confidence": 0.91,
            "model_version": "test-v1",
        }

    async def mock_ai_status():
        return {
            "status": "ok",
            "model_ready": True,
        }

    monkeypatch.setattr("app.routes.identify.classify_image", mock_classify)
    monkeypatch.setattr("app.routes.identify.get_ai_status", mock_ai_status)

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

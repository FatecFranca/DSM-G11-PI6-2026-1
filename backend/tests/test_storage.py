from pathlib import Path

import pytest

from app.services.storage import ler_imagem, salvar_imagem


def test_storage_local_roundtrip(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.storage.settings.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("app.services.storage.settings.S3_ENDPOINT_URL", None)

    key = salvar_imagem(7, "produto.png", b"imagem")

    assert key.startswith("7/")
    assert key.endswith(".png")
    assert ler_imagem(key) == b"imagem"
    assert (Path(tmp_path) / key).exists()


def test_storage_local_bloqueia_path_traversal(monkeypatch, tmp_path):
    monkeypatch.setattr("app.services.storage.settings.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("app.services.storage.settings.S3_ENDPOINT_URL", None)

    with pytest.raises(ValueError, match="inválida"):
        ler_imagem("../segredo.txt")

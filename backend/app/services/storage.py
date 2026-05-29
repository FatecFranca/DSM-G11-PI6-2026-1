import uuid
from pathlib import Path

from app.config import settings


def salvar_imagem(usuario_id: int, nome_original: str, conteudo: bytes) -> str:
    """Salva imagem em disco e retorna caminho relativo para o banco."""
    ext = Path(nome_original or "foto.jpg").suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"

    pasta = Path(settings.UPLOAD_DIR) / str(usuario_id)
    pasta.mkdir(parents=True, exist_ok=True)

    nome = f"{uuid.uuid4().hex}{ext}"
    caminho = pasta / nome
    caminho.write_bytes(conteudo)

    return f"{usuario_id}/{nome}"

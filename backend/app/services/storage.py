import uuid
from pathlib import Path

from app.config import settings


def _s3_enabled() -> bool:
    return bool(
        settings.S3_ENDPOINT_URL
        and settings.S3_ACCESS_KEY
        and settings.S3_SECRET_KEY
    )


def _s3_client():
    import boto3

    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name=settings.S3_REGION,
    )


def salvar_imagem(usuario_id: int, nome_original: str, conteudo: bytes) -> str:
    ext = Path(nome_original or "foto.jpg").suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"

    key = f"{usuario_id}/{uuid.uuid4().hex}{ext}"
    if _s3_enabled():
        _s3_client().put_object(
            Bucket=settings.S3_BUCKET,
            Key=key,
            Body=conteudo,
            ContentType={".png": "image/png", ".webp": "image/webp"}.get(ext, "image/jpeg"),
        )
        return key

    path = Path(settings.UPLOAD_DIR) / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(conteudo)
    return key


def ler_imagem(key: str) -> bytes:
    if _s3_enabled():
        response = _s3_client().get_object(Bucket=settings.S3_BUCKET, Key=key)
        return response["Body"].read()

    upload_root = Path(settings.UPLOAD_DIR).resolve()
    path = (upload_root / key).resolve()
    if upload_root not in path.parents:
        raise ValueError("Chave de imagem inválida.")
    return path.read_bytes()

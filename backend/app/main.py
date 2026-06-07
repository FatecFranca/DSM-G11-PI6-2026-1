from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import models  # noqa: F401
from app.db.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.identify import router as identify_router
from app.routes.analytics import router as analytics_router
from app.messaging import broker_available
from app.services.storage import ler_imagem
from app.observability import INSTANCE_ID, request_logging_middleware

if settings.DB_CREATE_ALL:
    Base.metadata.create_all(bind=engine)

upload_path = Path(settings.UPLOAD_DIR)
upload_path.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="HortiVision API",
    description="API de identificação de frutas e hortaliças por imagem.",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(request_logging_middleware)

app.include_router(auth_router, prefix="/api/v1/auth", tags=["autenticação"])
app.include_router(identify_router, prefix="/api/v1", tags=["identificação"])
app.include_router(analytics_router, prefix="/api/v1/analytics", tags=["mineração de dados"])


@app.get("/uploads/{key:path}", tags=["imagens"])
def get_upload(key: str):
    try:
        content = ler_imagem(key)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Imagem não encontrada.") from exc
    media_type = {".png": "image/png", ".webp": "image/webp"}.get(
        Path(key).suffix.lower(),
        "image/jpeg",
    )
    return Response(content=content, media_type=media_type)


@app.get("/health", tags=["sistema"])
async def health():
    ai_status = "unknown"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{settings.AI_SERVICE_URL}/health")
            if resp.status_code == 200:
                ai_status = resp.json().get("status", "ok")
            else:
                ai_status = "error"
    except Exception:
        ai_status = "unreachable"

    messaging_status = "ok" if await broker_available() else "unreachable"

    return {
        "status": "ok",
        "ai_service": ai_status,
        "messaging": messaging_status,
        "instance": INSTANCE_ID,
    }


@app.get("/api/v1/status/instancia", tags=["sistema"])
def instance_status():
    return {"status": "ok", "instance": INSTANCE_ID}

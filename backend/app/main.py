from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db import models  # noqa: F401
from app.db.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.identify import router as identify_router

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

app.mount("/uploads", StaticFiles(directory=str(upload_path)), name="uploads")
app.include_router(auth_router, prefix="/api/v1/auth", tags=["autenticação"])
app.include_router(identify_router, prefix="/api/v1", tags=["identificação"])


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

    return {
        "status": "ok",
        "ai_service": ai_status,
    }

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.identify import router as identify_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HortiVision API",
    description="API de identificação de frutas e hortaliças por imagem.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router,     prefix="/api/v1/auth",  tags=["autenticação"])
app.include_router(identify_router, prefix="/api/v1",       tags=["identificação"])


@app.get("/health", tags=["sistema"])
def health():
    return {"status": "ok"}

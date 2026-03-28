from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegistroRequest(BaseModel):
    nome: str
    email: EmailStr
    senha: str


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str

    class Config:
        from_attributes = True


# ── Identificação ─────────────────────────────────────────────────────────────

class ResultadoIdentificacao(BaseModel):
    identificacao_id: int
    produto_codigo: str
    produto_nome: str
    confianca: float
    status: str
    processed_at: Optional[datetime]

    class Config:
        from_attributes = True


class HistoricoItem(BaseModel):
    id: int
    status: str
    imagem_url: Optional[str]
    created_at: datetime
    produto_nome: Optional[str] = None
    produto_codigo: Optional[str] = None
    confianca: Optional[float] = None

    class Config:
        from_attributes = True

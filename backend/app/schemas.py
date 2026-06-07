from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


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


class IdentificacaoResponse(BaseModel):
    identificacao_id: int
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None
    produto_codigo: Optional[str] = None
    produto_nome: Optional[str] = None
    confianca: Optional[float] = None
    revisar_manualmente: bool = False
    erro: Optional[str] = None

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

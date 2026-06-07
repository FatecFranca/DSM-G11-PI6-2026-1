from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey,
    Integer, Numeric, String, Text,
)
from sqlalchemy.orm import relationship

from app.db.database import Base


class Produto(Base):
    __tablename__ = "produtos"

    id         = Column(Integer, primary_key=True, index=True)
    codigo     = Column(String(50), unique=True, nullable=False, index=True)
    nome       = Column(String(100), nullable=False)
    categoria  = Column(String(50))
    ativo      = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    resultados = relationship("ResultadoIA", back_populates="produto")


class Usuario(Base):
    __tablename__ = "usuarios"

    id         = Column(Integer, primary_key=True, index=True)
    nome       = Column(String(100))
    email      = Column(String(100), unique=True, index=True)
    senha_hash = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    identificacoes = relationship("Identificacao", back_populates="usuario")


class Identificacao(Base):
    __tablename__ = "identificacoes"

    id           = Column(Integer, primary_key=True, index=True)
    imagem_url   = Column(Text)
    status       = Column(String(20), default="pendente", nullable=False)
    usuario_id   = Column(Integer, ForeignKey("usuarios.id"))
    created_at   = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    erro_mensagem = Column(Text, nullable=True)
    tentativas    = Column(Integer, default=0, nullable=False)

    usuario   = relationship("Usuario", back_populates="identificacoes")
    resultado = relationship("ResultadoIA", back_populates="identificacao", uselist=False)


class ResultadoIA(Base):
    __tablename__ = "resultados_ia"

    id               = Column(Integer, primary_key=True, index=True)
    identificacao_id = Column(Integer, ForeignKey("identificacoes.id", ondelete="CASCADE"))
    produto_id       = Column(Integer, ForeignKey("produtos.id"))
    confianca        = Column(Numeric(5, 4))
    modelo_versao    = Column(String(50))
    created_at       = Column(DateTime, default=datetime.utcnow)

    identificacao = relationship("Identificacao", back_populates="resultado")
    produto       = relationship("Produto", back_populates="resultados")

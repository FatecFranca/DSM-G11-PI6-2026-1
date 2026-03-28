from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import criar_token, hash_senha, usuario_atual, verificar_senha
from app.db.database import get_db
from app.db.models import Usuario
from app.schemas import LoginRequest, RegistroRequest, TokenResponse, UsuarioResponse

router = APIRouter()


@router.post("/registro", response_model=UsuarioResponse, status_code=201)
def registro(body: RegistroRequest, db: Session = Depends(get_db)):
    if db.query(Usuario).filter(Usuario.email == body.email).first():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado.")

    usuario = Usuario(
        nome=body.nome,
        email=body.email,
        senha_hash=hash_senha(body.senha),
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == body.email).first()
    if not usuario or not verificar_senha(body.senha, usuario.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
        )
    return TokenResponse(access_token=criar_token(usuario.id))


@router.get("/me", response_model=UsuarioResponse)
def me(usuario: Usuario = Depends(usuario_atual)):
    return usuario

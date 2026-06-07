from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.analytics import build_analytics
from app.auth import usuario_atual
from app.db.database import get_db
from app.db.models import Identificacao, ResultadoIA, Usuario

router = APIRouter()


@router.get("/resumo")
def resumo(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    records = (
        db.query(Identificacao)
        .options(
            joinedload(Identificacao.resultado)
            .joinedload(ResultadoIA.produto)
        )
        .filter(Identificacao.usuario_id == usuario.id)
        .order_by(Identificacao.created_at.asc())
        .all()
    )
    return build_analytics(records)

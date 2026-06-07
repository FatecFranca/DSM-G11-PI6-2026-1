from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.auth import usuario_atual
from app.config import settings
from app.db.database import get_db
from app.db.models import Identificacao, Usuario
from app.messaging import broker_available, publish_identification
from app.schemas import HistoricoItem, IdentificacaoResponse
from app.services.ai_client import get_ai_status
from app.services.storage import salvar_imagem

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


def serialize_identification(identification: Identificacao) -> IdentificacaoResponse:
    product = None
    confidence = None
    if identification.resultado and identification.resultado.produto:
        product = identification.resultado.produto
        confidence = float(identification.resultado.confianca)

    return IdentificacaoResponse(
        identificacao_id=identification.id,
        status=identification.status,
        created_at=identification.created_at,
        processed_at=identification.processed_at,
        produto_codigo=product.codigo if product else None,
        produto_nome=product.nome if product else None,
        confianca=confidence,
        revisar_manualmente=(
            confidence is not None and confidence < settings.CONFIDENCE_WARN_THRESHOLD
        ),
        erro=identification.erro_mensagem,
    )


@router.get("/status/modelo")
async def status_modelo():
    status_data = await get_ai_status()
    return {
        "disponivel": bool(status_data.get("model_ready")),
        "status": status_data.get("status", "unknown"),
    }


@router.get("/status/mensageria")
async def status_mensageria():
    available = await broker_available()
    return {
        "disponivel": available,
        "status": "ok" if available else "unreachable",
    }


@router.post(
    "/identificar",
    response_model=IdentificacaoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def identificar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Formato não suportado. Use JPEG, PNG ou WebP.")

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Imagem maior que 10 MB.")

    image_path = salvar_imagem(usuario.id, file.filename or "foto.jpg", image_bytes)
    identification = Identificacao(
        imagem_url=image_path,
        status="pendente",
        usuario_id=usuario.id,
    )
    db.add(identification)
    db.commit()
    db.refresh(identification)

    try:
        await publish_identification(
            {
                "identificacao_id": identification.id,
                "usuario_id": usuario.id,
                "imagem_url": image_path,
            }
        )
    except Exception as exc:
        identification.status = "erro"
        identification.erro_mensagem = "Não foi possível publicar a tarefa na fila."
        db.commit()
        raise HTTPException(
            status_code=503,
            detail="Mensageria indisponível. Tente novamente em instantes.",
        ) from exc

    return serialize_identification(identification)


@router.get("/identificar/{identification_id}", response_model=IdentificacaoResponse)
def consultar_identificacao(
    identification_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    identification = (
        db.query(Identificacao)
        .filter(
            Identificacao.id == identification_id,
            Identificacao.usuario_id == usuario.id,
        )
        .first()
    )
    if not identification:
        raise HTTPException(status_code=404, detail="Identificação não encontrada.")
    return serialize_identification(identification)


@router.get("/historico", response_model=list[HistoricoItem])
def historico(
    limit: int = 20,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    records = (
        db.query(Identificacao)
        .filter(Identificacao.usuario_id == usuario.id)
        .order_by(Identificacao.created_at.desc())
        .limit(min(limit, 100))
        .all()
    )

    items = []
    for record in records:
        item = HistoricoItem(
            id=record.id,
            status=record.status,
            imagem_url=f"/uploads/{record.imagem_url}" if record.imagem_url else None,
            created_at=record.created_at,
        )
        if record.resultado and record.resultado.produto:
            item.produto_nome = record.resultado.produto.nome
            item.produto_codigo = record.resultado.produto.codigo
            item.confianca = float(record.resultado.confianca)
        items.append(item)

    return items

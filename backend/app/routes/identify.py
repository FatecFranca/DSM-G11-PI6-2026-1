from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth import usuario_atual
from app.config import settings
from app.db.database import get_db
from app.db.models import Identificacao, Produto, ResultadoIA, Usuario
from app.schemas import HistoricoItem, ResultadoIdentificacao
from app.services.ai_client import AIServiceError, classify_image, get_ai_status
from app.services.storage import salvar_imagem

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.get("/status/modelo")
async def status_modelo():
    status = await get_ai_status()
    return {
        "disponivel": bool(status.get("model_ready")),
        "status": status.get("status", "unknown"),
    }


@router.post("/identificar", response_model=ResultadoIdentificacao)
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

    imagem_path = salvar_imagem(usuario.id, file.filename or "foto.jpg", image_bytes)

    identificacao = Identificacao(
        imagem_url=imagem_path,
        status="processando",
        usuario_id=usuario.id,
    )
    db.add(identificacao)
    db.commit()
    db.refresh(identificacao)

    try:
        result = await classify_image(image_bytes, file.filename or "image.jpg")
    except AIServiceError as exc:
        identificacao.status = "erro"
        db.commit()
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    produto = db.query(Produto).filter(Produto.codigo == result["product_code"]).first()
    if not produto:
        produto = Produto(codigo=result["product_code"], nome=result["product_name"])
        db.add(produto)
        db.commit()
        db.refresh(produto)

    confianca = float(result["confidence"])
    resultado = ResultadoIA(
        identificacao_id=identificacao.id,
        produto_id=produto.id,
        confianca=confianca,
        modelo_versao=result.get("model_version", "fruits360-cnn-v1"),
    )
    db.add(resultado)

    identificacao.status = "concluido"
    identificacao.processed_at = datetime.utcnow()
    db.commit()

    revisar = confianca < settings.CONFIDENCE_WARN_THRESHOLD

    return ResultadoIdentificacao(
        identificacao_id=identificacao.id,
        produto_codigo=produto.codigo,
        produto_nome=produto.nome,
        confianca=confianca,
        status=identificacao.status,
        processed_at=identificacao.processed_at,
        revisar_manualmente=revisar,
    )


@router.get("/historico", response_model=list[HistoricoItem])
def historico(
    limit: int = 20,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    registros = (
        db.query(Identificacao)
        .filter(Identificacao.usuario_id == usuario.id)
        .order_by(Identificacao.created_at.desc())
        .limit(min(limit, 100))
        .all()
    )

    itens = []
    for reg in registros:
        item = HistoricoItem(
            id=reg.id,
            status=reg.status,
            imagem_url=f"/uploads/{reg.imagem_url}" if reg.imagem_url else None,
            created_at=reg.created_at,
        )
        if reg.resultado and reg.resultado.produto:
            item.produto_nome = reg.resultado.produto.nome
            item.produto_codigo = reg.resultado.produto.codigo
            item.confianca = float(reg.resultado.confianca)
        itens.append(item)

    return itens

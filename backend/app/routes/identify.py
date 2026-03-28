from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth import usuario_atual
from app.db.database import get_db
from app.db.models import Identificacao, Produto, ResultadoIA, Usuario
from app.schemas import HistoricoItem, ResultadoIdentificacao
from app.services.ai_client import classify_image

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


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

    # Cria registro pendente
    identificacao = Identificacao(
        imagem_url=file.filename,
        status="processando",
        usuario_id=usuario.id,
    )
    db.add(identificacao)
    db.commit()
    db.refresh(identificacao)

    # Chama o serviço de IA
    try:
        result = await classify_image(image_bytes, file.filename or "image.jpg")
    except Exception as exc:
        identificacao.status = "erro"
        db.commit()
        raise HTTPException(status_code=502, detail=f"Serviço de IA indisponível: {exc}") from exc

    # Busca ou cria o produto
    produto = db.query(Produto).filter(Produto.codigo == result["product_code"]).first()
    if not produto:
        produto = Produto(codigo=result["product_code"], nome=result["product_name"])
        db.add(produto)
        db.commit()
        db.refresh(produto)

    # Salva o resultado
    resultado = ResultadoIA(
        identificacao_id=identificacao.id,
        produto_id=produto.id,
        confianca=result["confidence"],
        modelo_versao="fruits360-mock-v1",
    )
    db.add(resultado)

    identificacao.status = "concluido"
    identificacao.processed_at = datetime.utcnow()
    db.commit()

    return ResultadoIdentificacao(
        identificacao_id=identificacao.id,
        produto_codigo=produto.codigo,
        produto_nome=produto.nome,
        confianca=float(result["confidence"]),
        status=identificacao.status,
        processed_at=identificacao.processed_at,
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
            imagem_url=reg.imagem_url,
            created_at=reg.created_at,
        )
        if reg.resultado and reg.resultado.produto:
            item.produto_nome = reg.resultado.produto.nome
            item.produto_codigo = reg.resultado.produto.codigo
            item.confianca = float(reg.resultado.confianca)
        itens.append(item)

    return itens

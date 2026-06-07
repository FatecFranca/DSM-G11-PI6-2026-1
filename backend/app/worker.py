import asyncio
import json
import logging
from datetime import datetime

from aio_pika.abc import AbstractIncomingMessage

from app.config import settings
from app.db.database import SessionLocal
from app.db.models import Identificacao, Produto, ResultadoIA
from app.messaging import (
    DLQ_ROUTING_KEY,
    RETRY_ROUTING_KEY,
    connect,
    declare_topology,
    persistent_message,
)
from app.services.ai_client import classify_image
from app.services.storage import ler_imagem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hortivision.worker")


async def process_identification(identification_id: int) -> None:
    db = SessionLocal()
    try:
        identification = db.get(Identificacao, identification_id)
        if not identification:
            raise ValueError(f"Identificação {identification_id} não encontrada.")
        if identification.status == "concluido":
            return

        identification.status = "processando"
        identification.tentativas = (identification.tentativas or 0) + 1
        identification.erro_mensagem = None
        db.commit()

        image_bytes = ler_imagem(identification.imagem_url)
        filename = identification.imagem_url.rsplit("/", 1)[-1]
        result = await classify_image(image_bytes, filename)

        product = db.query(Produto).filter(Produto.codigo == result["product_code"]).first()
        if not product:
            product = Produto(codigo=result["product_code"], nome=result["product_name"])
            db.add(product)
            db.flush()

        if identification.resultado:
            identification.resultado.produto = product
            identification.resultado.confianca = float(result["confidence"])
            identification.resultado.modelo_versao = result.get("model_version", "fruits360-cnn-v1")
        else:
            db.add(
                ResultadoIA(
                    identificacao=identification,
                    produto=product,
                    confianca=float(result["confidence"]),
                    modelo_versao=result.get("model_version", "fruits360-cnn-v1"),
                )
            )

        identification.status = "concluido"
        identification.processed_at = datetime.utcnow()
        identification.erro_mensagem = None
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def mark_failed(identification_id: int, error: str) -> None:
    db = SessionLocal()
    try:
        identification = db.get(Identificacao, identification_id)
        if identification:
            identification.status = "erro"
            identification.processed_at = datetime.utcnow()
            identification.erro_mensagem = error[:1000]
            db.commit()
    finally:
        db.close()


async def handle_message(message: AbstractIncomingMessage) -> None:
    try:
        payload = json.loads(message.body)
        identification_id = int(payload["identificacao_id"])
        await process_identification(identification_id)
        await message.ack()
        logger.info("Identificação %s concluída.", identification_id)
    except Exception as exc:
        retry_count = int((message.headers or {}).get("x-retry-count", 0))
        payload = json.loads(message.body)
        identification_id = int(payload.get("identificacao_id", 0))
        channel = message.channel

        if retry_count < settings.RABBITMQ_MAX_RETRIES:
            exchange = await channel.get_exchange(settings.RABBITMQ_RETRY_EXCHANGE)
            await exchange.publish(
                persistent_message(payload, {"x-retry-count": retry_count + 1}),
                routing_key=RETRY_ROUTING_KEY,
                mandatory=True,
            )
            logger.warning(
                "Identificação %s falhou; retry %s/%s: %s",
                identification_id,
                retry_count + 1,
                settings.RABBITMQ_MAX_RETRIES,
                exc,
            )
        else:
            mark_failed(identification_id, str(exc))
            exchange = await channel.get_exchange(settings.RABBITMQ_DLX_EXCHANGE)
            await exchange.publish(
                persistent_message(
                    {**payload, "erro": str(exc)},
                    {"x-retry-count": retry_count},
                ),
                routing_key=DLQ_ROUTING_KEY,
                mandatory=True,
            )
            logger.exception("Identificação %s enviada para a DLQ.", identification_id)

        await message.ack()


async def main() -> None:
    connection = await connect()
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    await declare_topology(channel)
    queue = await channel.get_queue(settings.RABBITMQ_QUEUE)
    await queue.consume(handle_message, no_ack=False)
    logger.info("Worker aguardando mensagens em %s.", settings.RABBITMQ_QUEUE)
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())

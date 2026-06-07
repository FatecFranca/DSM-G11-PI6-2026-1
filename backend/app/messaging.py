import json
from collections.abc import Mapping

import aio_pika
from aio_pika import DeliveryMode, ExchangeType, Message
from aio_pika.abc import AbstractChannel, AbstractRobustConnection

from app.config import settings

ROUTING_KEY = "identificacao.processar"
RETRY_ROUTING_KEY = "identificacao.retry"
DLQ_ROUTING_KEY = "identificacao.falhou"


async def connect() -> AbstractRobustConnection:
    return await aio_pika.connect_robust(settings.RABBITMQ_URL)


async def declare_topology(channel: AbstractChannel) -> None:
    main_exchange = await channel.declare_exchange(
        settings.RABBITMQ_EXCHANGE,
        ExchangeType.DIRECT,
        durable=True,
    )
    retry_exchange = await channel.declare_exchange(
        settings.RABBITMQ_RETRY_EXCHANGE,
        ExchangeType.DIRECT,
        durable=True,
    )
    dlx_exchange = await channel.declare_exchange(
        settings.RABBITMQ_DLX_EXCHANGE,
        ExchangeType.DIRECT,
        durable=True,
    )

    main_queue = await channel.declare_queue(
        settings.RABBITMQ_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": settings.RABBITMQ_DLX_EXCHANGE,
            "x-dead-letter-routing-key": DLQ_ROUTING_KEY,
        },
    )
    retry_queue = await channel.declare_queue(
        settings.RABBITMQ_RETRY_QUEUE,
        durable=True,
        arguments={
            "x-message-ttl": settings.RABBITMQ_RETRY_DELAY_MS,
            "x-dead-letter-exchange": settings.RABBITMQ_EXCHANGE,
            "x-dead-letter-routing-key": ROUTING_KEY,
        },
    )
    dlq = await channel.declare_queue(settings.RABBITMQ_DLQ, durable=True)

    await main_queue.bind(main_exchange, ROUTING_KEY)
    await retry_queue.bind(retry_exchange, RETRY_ROUTING_KEY)
    await dlq.bind(dlx_exchange, DLQ_ROUTING_KEY)


def persistent_message(payload: Mapping, headers: Mapping | None = None) -> Message:
    return Message(
        body=json.dumps(payload).encode("utf-8"),
        content_type="application/json",
        delivery_mode=DeliveryMode.PERSISTENT,
        headers=dict(headers or {}),
    )


async def publish_identification(payload: Mapping) -> None:
    connection = await connect()
    try:
        channel = await connection.channel(publisher_confirms=True)
        await declare_topology(channel)
        exchange = await channel.get_exchange(settings.RABBITMQ_EXCHANGE)
        await exchange.publish(
            persistent_message(payload, {"x-retry-count": 0}),
            routing_key=ROUTING_KEY,
            mandatory=True,
        )
    finally:
        await connection.close()


async def broker_available() -> bool:
    try:
        connection = await connect()
        await connection.close()
        return True
    except Exception:
        return False

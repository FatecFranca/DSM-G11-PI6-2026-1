import asyncio
import json

from aio_pika import DeliveryMode

from app.config import settings
from app.messaging import persistent_message


def test_mensagem_e_persistente():
    message = persistent_message(
        {"identificacao_id": 42},
        {"x-retry-count": 2},
    )

    assert message.delivery_mode == DeliveryMode.PERSISTENT
    assert message.content_type == "application/json"
    assert message.headers["x-retry-count"] == 2
    assert b'"identificacao_id": 42' in message.body


class FakeExchange:
    def __init__(self, name):
        self.name = name
        self.published = []

    async def publish(self, message, routing_key, mandatory):
        self.published.append((message, routing_key, mandatory))


class FakeChannel:
    def __init__(self):
        self.exchanges = {}

    async def get_exchange(self, name):
        exchange = self.exchanges.setdefault(name, FakeExchange(name))
        return exchange


class FakeIncomingMessage:
    def __init__(self, retry_count):
        self.body = json.dumps({"identificacao_id": 42}).encode()
        self.headers = {"x-retry-count": retry_count}
        self.channel = FakeChannel()
        self.acked = False

    async def ack(self):
        self.acked = True


def test_falha_temporaria_publica_retry(monkeypatch):
    async def fail(_):
        raise RuntimeError("IA temporariamente indisponível")

    monkeypatch.setattr("app.worker.process_identification", fail)
    from app.worker import handle_message

    incoming = FakeIncomingMessage(retry_count=0)
    asyncio.run(handle_message(incoming))

    exchange = incoming.channel.exchanges[settings.RABBITMQ_RETRY_EXCHANGE]
    published, routing_key, mandatory = exchange.published[0]
    assert published.headers["x-retry-count"] == 1
    assert routing_key == "identificacao.retry"
    assert mandatory is True
    assert incoming.acked is True


def test_falha_definitiva_publica_dlq(monkeypatch):
    async def fail(_):
        raise RuntimeError("modelo não encontrado")

    failed = []
    monkeypatch.setattr("app.worker.process_identification", fail)
    monkeypatch.setattr("app.worker.mark_failed", lambda identification_id, error: failed.append((identification_id, error)))
    from app.worker import handle_message

    incoming = FakeIncomingMessage(retry_count=settings.RABBITMQ_MAX_RETRIES)
    asyncio.run(handle_message(incoming))

    exchange = incoming.channel.exchanges[settings.RABBITMQ_DLX_EXCHANGE]
    published, routing_key, mandatory = exchange.published[0]
    assert b"modelo n" in published.body
    assert routing_key == "identificacao.falhou"
    assert mandatory is True
    assert failed == [(42, "modelo não encontrado")]
    assert incoming.acked is True

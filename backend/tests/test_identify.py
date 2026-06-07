import asyncio


def _token(client, email="joao@test.com"):
    client.post(
        "/api/v1/auth/registro",
        json={"nome": "João", "email": email, "senha": "senha123"},
    )
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "senha": "senha123"},
    )
    return login.json()["access_token"]


def _png():
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x01\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )


def test_identificar_requer_auth(client):
    res = client.post("/api/v1/identificar", files={"file": ("x.jpg", b"fake", "image/jpeg")})
    assert res.status_code == 401


def test_identificar_publica_tarefa(client, published_messages):
    token = _token(client)
    res = client.post(
        "/api/v1/identificar",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("morango.png", _png(), "image/png")},
    )

    assert res.status_code == 202
    body = res.json()
    assert body["status"] == "pendente"
    assert body["produto_nome"] is None
    assert len(published_messages) == 1
    assert published_messages[0]["identificacao_id"] == body["identificacao_id"]
    assert published_messages[0]["usuario_id"] > 0
    assert published_messages[0]["imagem_url"].endswith(".png")


def test_worker_processa_e_persiste_resultado(client, monkeypatch):
    token = _token(client)
    created = client.post(
        "/api/v1/identificar",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("morango.png", _png(), "image/png")},
    ).json()

    async def mock_classify(image_bytes: bytes, filename: str):
        assert image_bytes
        return {
            "product_name": "Strawberry",
            "product_code": "3176",
            "confidence": 0.91,
            "model_version": "test-v1",
        }

    monkeypatch.setattr("app.worker.classify_image", mock_classify)
    from app.worker import process_identification

    asyncio.run(process_identification(created["identificacao_id"]))

    result = client.get(
        f"/api/v1/identificar/{created['identificacao_id']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert result.status_code == 200
    body = result.json()
    assert body["status"] == "concluido"
    assert body["produto_nome"] == "Strawberry"
    assert body["produto_codigo"] == "3176"
    assert body["confianca"] > 0.5
    assert body["revisar_manualmente"] is False


def test_usuario_nao_consulta_identificacao_de_outro(client):
    first_token = _token(client, "primeiro@test.com")
    created = client.post(
        "/api/v1/identificar",
        headers={"Authorization": f"Bearer {first_token}"},
        files={"file": ("morango.png", _png(), "image/png")},
    ).json()
    second_token = _token(client, "segundo@test.com")

    res = client.get(
        f"/api/v1/identificar/{created['identificacao_id']}",
        headers={"Authorization": f"Bearer {second_token}"},
    )
    assert res.status_code == 404


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["messaging"] == "ok"


def test_status_servicos(client):
    model = client.get("/api/v1/status/modelo")
    messaging = client.get("/api/v1/status/mensageria")
    assert model.json() == {"disponivel": True, "status": "ok"}
    assert messaging.json() == {"disponivel": True, "status": "ok"}

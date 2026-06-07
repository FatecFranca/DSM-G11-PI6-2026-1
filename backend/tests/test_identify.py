def _token(client):
    client.post(
        "/api/v1/auth/registro",
        json={"nome": "João", "email": "joao@test.com", "senha": "senha123"},
    )
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "joao@test.com", "senha": "senha123"},
    )
    return login.json()["access_token"]


def test_identificar_requer_auth(client):
    res = client.post("/api/v1/identificar", files={"file": ("x.jpg", b"fake", "image/jpeg")})
    assert res.status_code == 401


def test_identificar_com_imagem(client):
    token = _token(client)
    png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x01\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    res = client.post(
        "/api/v1/identificar",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("morango.png", png, "image/png")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["produto_nome"] == "Strawberry"
    assert body["produto_codigo"] == "3176"
    assert body["confianca"] > 0.5
    assert body["revisar_manualmente"] is False


def test_health(client):
    assert client.get("/health").status_code == 200


def test_status_modelo(client):
    res = client.get("/api/v1/status/modelo")
    assert res.status_code == 200
    assert res.json() == {
        "disponivel": True,
        "status": "ok",
    }

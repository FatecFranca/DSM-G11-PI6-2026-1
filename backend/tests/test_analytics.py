from app.analytics import kmeans


def test_kmeans_agrupa_pontos_proximos():
    result = kmeans([[8, 0.9], [9, 0.88], [18, 0.5], [19, 0.45]], k=2)

    assert len(result["centroids"]) == 2
    assert len(set(result["assignments"])) == 2


def test_analytics_exige_autenticacao(client):
    response = client.get("/api/v1/analytics/resumo")
    assert response.status_code == 401


def test_analytics_retorna_resumo_vazio(client):
    client.post(
        "/api/v1/auth/registro",
        json={"nome": "Ana", "email": "ana@test.com", "senha": "senha123"},
    )
    token = client.post(
        "/api/v1/auth/login",
        json={"email": "ana@test.com", "senha": "senha123"},
    ).json()["access_token"]

    response = client.get(
        "/api/v1/analytics/resumo",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["clusters"] == []

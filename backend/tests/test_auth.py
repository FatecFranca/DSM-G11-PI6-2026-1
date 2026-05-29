def test_registro_e_login(client):
    res = client.post(
        "/api/v1/auth/registro",
        json={"nome": "Maria", "email": "maria@test.com", "senha": "senha123"},
    )
    assert res.status_code == 201
    assert res.json()["email"] == "maria@test.com"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "maria@test.com", "senha": "senha123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    assert token

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["nome"] == "Maria"

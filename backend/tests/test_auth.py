def test_signup_and_login(client):
    payload = {
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "secret123",
    }
    res = client.post("/api/v1/auth/signup", json=payload)
    assert res.status_code == 201
    body = res.json()
    assert "access_token" in body
    assert body["user"]["email"] == "test@example.com"

    res2 = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "secret123"})
    assert res2.status_code == 200
    assert "access_token" in res2.json()


def test_login_wrong_password(client):
    client.post("/api/v1/auth/signup", json={
        "email": "a@b.com", "full_name": "A B", "password": "rightpass"
    })
    res = client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "wrongpass"})
    assert res.status_code == 401


def test_get_me_requires_token(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401

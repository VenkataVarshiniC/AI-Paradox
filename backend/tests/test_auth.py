def test_signup_login(client):
    payload = {"email": "test@x.com", "full_name": "Test User", "password": "secret123"}
    res = client.post("/api/v1/auth/signup", json=payload)
    assert res.status_code == 201
    assert "access_token" in res.json()

    res2 = client.post("/api/v1/auth/login", json={"email": "test@x.com", "password": "secret123"})
    assert res2.status_code == 200
    assert "access_token" in res2.json()


def test_wrong_password(client):
    client.post("/api/v1/auth/signup", json={"email": "a@b.com", "full_name": "A", "password": "right"})
    res = client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "wrong"})
    assert res.status_code == 401


def test_me_requires_auth(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401

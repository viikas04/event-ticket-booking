"""Registration and login (token-based authentication)."""


def register(client, email="vikas@example.com", password="secret123", name="Vikas"):
    return client.post("/api/auth/register", json={"name": name, "email": email, "password": password})


def test_register_creates_user_and_hides_password(client):
    res = register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "vikas@example.com"
    assert body["name"] == "Vikas"
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    register(client)
    res = register(client)
    assert res.status_code == 409
    assert "already registered" in res.json()["detail"]


def test_register_rejects_short_password(client):
    res = register(client, password="123")
    assert res.status_code == 422


def test_admin_email_gets_admin_role(client):
    res = register(client, email="admin@tickets.dev")
    assert res.json()["role"] == "admin"


def test_login_returns_jwt_for_valid_credentials(client):
    register(client)
    res = client.post("/api/auth/login", json={"email": "vikas@example.com", "password": "secret123"})
    assert res.status_code == 200
    body = res.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2  # header.payload.signature
    assert body["user"]["email"] == "vikas@example.com"


def test_login_rejects_wrong_password(client):
    register(client)
    res = client.post("/api/auth/login", json={"email": "vikas@example.com", "password": "wrong-pass"})
    assert res.status_code == 401


def test_login_rejects_unknown_email(client):
    res = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "secret123"})
    assert res.status_code == 401

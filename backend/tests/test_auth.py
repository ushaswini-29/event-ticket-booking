from tests.conftest import auth, register


def test_register_returns_token_and_hides_password(client):
    res = client.post("/api/auth/register", json={"name": "A", "email": "a@x.com", "password": "secret123"})
    assert res.status_code == 201
    body = res.json()
    assert body["access_token"]
    assert body["user"]["email"] == "a@x.com"
    assert body["user"]["role"] == "user"
    assert "password" not in str(body)


def test_register_duplicate_email_rejected(client):
    register(client, "dup@x.com")
    res = client.post("/api/auth/register", json={"name": "B", "email": "DUP@x.com", "password": "secret123"})
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


def test_register_validates_input(client):
    assert client.post("/api/auth/register", json={"name": "A", "email": "bad", "password": "secret123"}).status_code == 422
    assert client.post("/api/auth/register", json={"name": "A", "email": "a@x.com", "password": "123"}).status_code == 422


def test_admin_role_assigned_for_configured_email(client):
    res = client.post("/api/auth/register", json={"name": "Boss", "email": "admin@test.com", "password": "secret123"})
    assert res.json()["user"]["role"] == "admin"


def test_login_success(client):
    register(client, "l@x.com")
    res = client.post("/api/auth/login", json={"email": "l@x.com", "password": "secret123"})
    assert res.status_code == 200
    assert res.json()["access_token"]


def test_login_wrong_password_and_unknown_user(client):
    register(client, "l@x.com")
    assert client.post("/api/auth/login", json={"email": "l@x.com", "password": "nope"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "no@x.com", "password": "secret123"}).status_code == 401


def test_protected_endpoint_requires_valid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers=auth("garbage")).status_code == 401

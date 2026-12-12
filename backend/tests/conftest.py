import os

os.environ["ADMIN_EMAILS"] = "admin@test.com"

from datetime import timedelta  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.timeutil import utcnow  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False)

    def override():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def register(client, email, name="Test User", password="secret123"):
    res = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert res.status_code == 201, res.text
    return res.json()["access_token"]


@pytest.fixture()
def admin_token(client):
    return register(client, "admin@test.com", "Admin")


@pytest.fixture()
def user_token(client):
    return register(client, "user@test.com", "User")


@pytest.fixture()
def other_token(client):
    return register(client, "other@test.com", "Other")


@pytest.fixture()
def make_event(client, admin_token):
    counter = {"n": 0}

    def _make(days=7, **overrides):
        counter["n"] += 1
        payload = {
            "code": f"EVT{counter['n']}",
            "name": "Rock Night",
            "venue": "City Arena",
            "category": "concert",
            "starts_at": (utcnow() + timedelta(days=days)).isoformat() + "Z",
            "price": 50.0,
            "seats_available": 10,
        }
        payload.update(overrides)
        res = client.post("/api/events", json=payload, headers=auth(admin_token))
        assert res.status_code == 201, res.text
        return res.json()

    return _make

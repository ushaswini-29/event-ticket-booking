from datetime import timedelta

from app.timeutil import utcnow
from tests.conftest import auth


def payload(**kw):
    base = {
        "code": "NEW1", "name": "Jazz Evening", "venue": "Blue Hall", "category": "Concert",
        "starts_at": (utcnow() + timedelta(days=3)).isoformat() + "Z", "price": 20, "seats_available": 5,
    }
    base.update(kw)
    return base


def test_admin_can_create_event(client, admin_token):
    res = client.post("/api/events", json=payload(), headers=auth(admin_token))
    assert res.status_code == 201
    body = res.json()
    assert body["id"] and body["code"] == "NEW1" and body["category"] == "concert"
    assert body["starts_at"].endswith("Z")


def test_non_admin_cannot_create_update_delete_or_add_seats(client, user_token, make_event):
    ev = make_event()
    h = auth(user_token)
    assert client.post("/api/events", json=payload(), headers=h).status_code == 403
    assert client.put(f"/api/events/{ev['id']}", json={"name": "x"}, headers=h).status_code == 403
    assert client.delete(f"/api/events/{ev['id']}", headers=h).status_code == 403
    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 5}, headers=h).status_code == 403


def test_duplicate_event_code_rejected_on_create(client, admin_token, make_event):
    make_event(code="SAME")
    res = client.post("/api/events", json=payload(code="SAME"), headers=auth(admin_token))
    assert res.status_code == 409
    assert "SAME" in res.json()["detail"]


def test_update_event_and_duplicate_code_rejected(client, admin_token, make_event):
    a = make_event(code="A1")
    make_event(code="B1")
    h = auth(admin_token)
    ok = client.put(f"/api/events/{a['id']}", json={"name": "Renamed", "code": "A1", "price": 99}, headers=h)
    assert ok.status_code == 200 and ok.json()["name"] == "Renamed" and ok.json()["price"] == 99
    dup = client.put(f"/api/events/{a['id']}", json={"code": "B1"}, headers=h)
    assert dup.status_code == 409


def test_update_and_delete_missing_event_404(client, admin_token):
    h = auth(admin_token)
    assert client.put("/api/events/999", json={"name": "x"}, headers=h).status_code == 404
    assert client.delete("/api/events/999", headers=h).status_code == 404


def test_delete_event(client, admin_token, user_token, make_event):
    ev = make_event()
    assert client.delete(f"/api/events/{ev['id']}", headers=auth(admin_token)).status_code == 204
    assert client.get("/api/events", headers=auth(user_token)).json() == []


def test_list_shows_only_upcoming_sorted(client, user_token, make_event):
    make_event(days=9, name="Later")
    make_event(days=-2, name="Past")
    make_event(days=2, name="Soon")
    names = [e["name"] for e in client.get("/api/events", headers=auth(user_token)).json()]
    assert names == ["Soon", "Later"]


def test_invalid_event_payload_rejected(client, admin_token):
    h = auth(admin_token)
    assert client.post("/api/events", json=payload(price=-1), headers=h).status_code == 422
    assert client.post("/api/events", json=payload(seats_available=-1), headers=h).status_code == 422
    assert client.post("/api/events", json=payload(name=""), headers=h).status_code == 422


def test_search_filters(client, user_token, make_event):
    make_event(name="Rock Fest", venue="Stadium", category="concert", price=100, days=5)
    make_event(name="Tech Summit", venue="Convention Center", category="conference", price=300, days=10)
    make_event(name="Derby", venue="Stadium", category="sports", price=40, days=20)
    h = auth(user_token)

    def names(**params):
        res = client.get("/api/events/search", params=params, headers=h)
        assert res.status_code == 200
        return [e["name"] for e in res.json()]

    assert names(q="rock") == ["Rock Fest"]
    assert names(venue="stadium") == ["Rock Fest", "Derby"]
    assert names(category="Conference") == ["Tech Summit"]
    assert names(min_price=50, max_price=150) == ["Rock Fest"]
    start = (utcnow() + timedelta(days=8)).isoformat() + "Z"
    end = (utcnow() + timedelta(days=15)).isoformat() + "Z"
    assert names(date_from=start, date_to=end) == ["Tech Summit"]
    assert names(q="nothing") == []


def test_add_seats(client, admin_token, make_event):
    ev = make_event(seats_available=10)
    res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 50}, headers=auth(admin_token))
    assert res.status_code == 200 and res.json()["seats_available"] == 60


def test_add_seats_rejects_invalid_values(client, admin_token, make_event):
    ev = make_event()
    h = auth(admin_token)
    for bad in (0, -5, 1.5, "10", None, True):
        res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": bad}, headers=h)
        assert res.status_code == 400, bad
    assert client.post("/api/events/999/add-seats", json={"seats": 5}, headers=h).status_code == 404

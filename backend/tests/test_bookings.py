import pytest

from tests.conftest import auth


def seats_of(client, token, event_id):
    events = client.get("/api/events", headers=auth(token)).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


def book(client, token, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=auth(token))


def test_successful_booking_records_details_and_reduces_seats(client, user_token, make_event):
    ev = make_event(price=25.5, seats_available=10)
    res = book(client, user_token, ev["id"], 3)
    assert res.status_code == 201
    body = res.json()
    assert body["tickets"] == 3 and body["status"] == "confirmed"
    assert body["total_price"] == 76.5
    assert body["booked_at"]
    assert seats_of(client, user_token, ev["id"]) == 7


def test_total_price_uses_price_at_booking_time(client, admin_token, user_token, make_event):
    ev = make_event(price=10)
    book(client, user_token, ev["id"], 2)
    client.put(f"/api/events/{ev['id']}", json={"price": 500}, headers=auth(admin_token))
    mine = client.get("/api/bookings/me", headers=auth(user_token)).json()
    assert mine[0]["total_price"] == 20


@pytest.mark.parametrize("bad", [0, -1, 1.5, "2", None, True])
def test_invalid_ticket_count_rejected_and_seats_unchanged(client, user_token, make_event, bad):
    ev = make_event(seats_available=10)
    res = book(client, user_token, ev["id"], bad)
    assert res.status_code == 400
    assert "whole number" in res.json()["detail"]
    assert seats_of(client, user_token, ev["id"]) == 10


def test_cannot_exceed_available_seats(client, user_token, make_event):
    ev = make_event(seats_available=3)
    res = book(client, user_token, ev["id"], 4)
    assert res.status_code == 400
    assert "3" in res.json()["detail"]
    assert seats_of(client, user_token, ev["id"]) == 3


def test_can_book_exactly_remaining_then_sold_out(client, user_token, other_token, make_event):
    ev = make_event(seats_available=2)
    assert book(client, user_token, ev["id"], 2).status_code == 201
    res = book(client, other_token, ev["id"], 1)
    assert res.status_code == 400 and "sold out" in res.json()["detail"]


def test_cannot_book_past_event(client, user_token, make_event):
    ev = make_event(days=-1)
    res = book(client, user_token, ev["id"], 1)
    assert res.status_code == 400 and "already started" in res.json()["detail"]


def test_book_unknown_event_404(client, user_token):
    assert book(client, user_token, 999, 1).status_code == 404


def test_booking_requires_auth(client, make_event):
    ev = make_event()
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}).status_code == 401


def test_my_bookings_only_returns_own(client, user_token, other_token, make_event):
    ev = make_event()
    book(client, user_token, ev["id"], 1)
    book(client, other_token, ev["id"], 2)
    mine = client.get("/api/bookings/me", headers=auth(user_token)).json()
    assert len(mine) == 1 and mine[0]["tickets"] == 1
    assert mine[0]["event"]["name"] == "Rock Night" and mine[0]["can_cancel"] is True


def test_cancel_returns_seats_and_marks_cancelled(client, user_token, make_event):
    ev = make_event(seats_available=10)
    bid = book(client, user_token, ev["id"], 4).json()["id"]
    res = client.post(f"/api/bookings/{bid}/cancel", headers=auth(user_token))
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled" and res.json()["can_cancel"] is False
    assert seats_of(client, user_token, ev["id"]) == 10


def test_cannot_cancel_twice(client, user_token, make_event):
    ev = make_event(seats_available=10)
    bid = book(client, user_token, ev["id"], 4).json()["id"]
    client.post(f"/api/bookings/{bid}/cancel", headers=auth(user_token))
    res = client.post(f"/api/bookings/{bid}/cancel", headers=auth(user_token))
    assert res.status_code == 400 and "already cancelled" in res.json()["detail"]
    assert seats_of(client, user_token, ev["id"]) == 10


def test_only_owner_can_cancel(client, user_token, other_token, make_event):
    ev = make_event()
    bid = book(client, user_token, ev["id"], 1).json()["id"]
    assert client.post(f"/api/bookings/{bid}/cancel", headers=auth(other_token)).status_code == 403


def test_cancel_missing_booking_404(client, user_token):
    assert client.post("/api/bookings/999/cancel", headers=auth(user_token)).status_code == 404


def test_cannot_cancel_after_event_started(client, admin_token, user_token, make_event):
    ev = make_event(days=1)
    bid = book(client, user_token, ev["id"], 1).json()["id"]
    past = "2000-01-01T00:00:00Z"
    client.put(f"/api/events/{ev['id']}", json={"starts_at": past}, headers=auth(admin_token))
    res = client.post(f"/api/bookings/{bid}/cancel", headers=auth(user_token))
    assert res.status_code == 400 and "started" in res.json()["detail"]
    mine = client.get("/api/bookings/me", headers=auth(user_token)).json()
    assert mine[0]["can_cancel"] is False

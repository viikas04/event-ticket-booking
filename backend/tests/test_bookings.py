"""Booking tickets, listing my bookings and cancelling."""
import pytest

from tests.factories import event_payload, past


@pytest.fixture()
def event(client, admin_headers):
    res = client.post("/api/events", json=event_payload(seats_available=10, price=500), headers=admin_headers)
    return res.json()


def seats_left(client, headers, event_id):
    return next(e for e in client.get("/api/events", headers=headers).json() if e["id"] == event_id)["seats_available"]


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


# ---- booking ---------------------------------------------------------------

def test_booking_requires_a_token(client, event):
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}).status_code == 401


def test_successful_booking_is_recorded_and_reduces_seats(client, user_headers, event):
    res = book(client, user_headers, event["id"], 3)
    assert res.status_code == 201
    body = res.json()
    assert body["event"]["id"] == event["id"]
    assert body["event"]["name"] == event["name"]
    assert body["tickets"] == 3
    assert body["total_price"] == 1500
    assert body["status"] == "confirmed"
    assert body["booked_at"]
    assert seats_left(client, user_headers, event["id"]) == 7


def test_total_price_uses_price_at_time_of_booking(client, admin_headers, user_headers, event):
    book(client, user_headers, event["id"], 2)
    client.put(f"/api/events/{event['id']}", json={"price": 9999}, headers=admin_headers)
    booking = client.get("/api/bookings/me", headers=user_headers).json()[0]
    assert booking["total_price"] == 1000


@pytest.mark.parametrize("tickets", [0, -1, 2.5, "two", None])
def test_invalid_ticket_count_is_rejected_and_seats_unchanged(client, user_headers, event, tickets):
    res = book(client, user_headers, event["id"], tickets)
    assert res.status_code == 422
    assert seats_left(client, user_headers, event["id"]) == 10


def test_cannot_book_more_tickets_than_available(client, user_headers, event):
    res = book(client, user_headers, event["id"], 11)
    assert res.status_code == 400
    assert "10 seat" in res.json()["detail"]
    assert seats_left(client, user_headers, event["id"]) == 10


def test_can_book_exactly_the_remaining_seats(client, user_headers, event):
    assert book(client, user_headers, event["id"], 10).status_code == 201
    assert seats_left(client, user_headers, event["id"]) == 0
    assert book(client, user_headers, event["id"], 1).status_code == 400


def test_cannot_book_an_event_that_has_started(client, admin_headers, user_headers):
    started = client.post("/api/events", json=event_payload(code="OLD", starts_at=past()), headers=admin_headers).json()
    res = book(client, user_headers, started["id"], 1)
    assert res.status_code == 400
    assert "already started" in res.json()["detail"]


def test_booking_unknown_event_returns_404(client, user_headers):
    assert book(client, user_headers, 999, 1).status_code == 404


# ---- my bookings -------------------------------------------------------------

def test_my_bookings_lists_only_my_bookings_newest_first(client, user_headers, other_user_headers, event):
    first = book(client, user_headers, event["id"], 1).json()
    second = book(client, user_headers, event["id"], 2).json()
    book(client, other_user_headers, event["id"], 1)

    res = client.get("/api/bookings/me", headers=user_headers)
    assert res.status_code == 200
    assert [b["id"] for b in res.json()] == [second["id"], first["id"]]


def test_my_bookings_requires_a_token(client):
    assert client.get("/api/bookings/me").status_code == 401


# ---- cancellation --------------------------------------------------------------

def test_cancel_marks_booking_cancelled_and_returns_seats(client, user_headers, event):
    booking = book(client, user_headers, event["id"], 4).json()
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"
    assert seats_left(client, user_headers, event["id"]) == 10


def test_booking_cannot_be_cancelled_twice(client, user_headers, event):
    booking = book(client, user_headers, event["id"], 4).json()
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 400
    assert "already cancelled" in res.json()["detail"]
    assert seats_left(client, user_headers, event["id"]) == 10


def test_only_the_owner_can_cancel(client, user_headers, other_user_headers, admin_headers, event):
    booking = book(client, user_headers, event["id"], 2).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_user_headers).status_code == 403
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=admin_headers).status_code == 403
    assert seats_left(client, user_headers, event["id"]) == 8


def test_cannot_cancel_after_event_has_started(client, admin_headers, user_headers, event):
    booking = book(client, user_headers, event["id"], 2).json()
    client.put(f"/api/events/{event['id']}", json={"starts_at": past()}, headers=admin_headers)
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 400
    assert "already started" in res.json()["detail"]


def test_cancel_unknown_booking_returns_404(client, user_headers):
    assert client.post("/api/bookings/999/cancel", headers=user_headers).status_code == 404


def test_deleting_an_event_removes_its_bookings(client, admin_headers, user_headers, event):
    book(client, user_headers, event["id"], 1)
    client.delete(f"/api/events/{event['id']}", headers=admin_headers)
    assert client.get("/api/bookings/me", headers=user_headers).json() == []

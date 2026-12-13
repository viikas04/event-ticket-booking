"""Event management, listing and search."""
from tests.factories import event_payload, future, past


def create(client, headers, **overrides):
    return client.post("/api/events", json=event_payload(**overrides), headers=headers)


# ---- protection ----------------------------------------------------------

def test_events_endpoints_require_a_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.post("/api/events", json=event_payload()).status_code == 401


def test_invalid_token_is_rejected(client):
    res = client.get("/api/events", headers={"Authorization": "Bearer not-a-real-token"})
    assert res.status_code == 401


def test_non_admin_cannot_create_event(client, user_headers):
    assert create(client, user_headers).status_code == 403


# ---- create --------------------------------------------------------------

def test_admin_creates_event(client, admin_headers):
    res = create(client, admin_headers)
    assert res.status_code == 201
    body = res.json()
    assert body["id"] > 0
    assert body["code"] == "EVT-001"
    assert body["category"] == "concert"
    assert body["seats_available"] == 100
    assert body["price"] == 1500.0


def test_duplicate_event_code_is_rejected(client, admin_headers):
    create(client, admin_headers)
    res = create(client, admin_headers, name="Another show")
    assert res.status_code == 409
    assert "EVT-001" in res.json()["detail"]


def test_event_code_uniqueness_ignores_case(client, admin_headers):
    create(client, admin_headers)
    assert create(client, admin_headers, code="evt-001").status_code == 409


def test_create_rejects_invalid_fields(client, admin_headers):
    assert create(client, admin_headers, category="picnic").status_code == 422
    assert create(client, admin_headers, price=-10).status_code == 422
    assert create(client, admin_headers, seats_available=-1).status_code == 422
    assert create(client, admin_headers, name="").status_code == 422


# ---- list ----------------------------------------------------------------

def test_list_returns_only_upcoming_events_sorted_by_date(client, admin_headers, user_headers):
    create(client, admin_headers, code="LATER", starts_at=future(days=20))
    create(client, admin_headers, code="SOON", starts_at=future(days=2))
    create(client, admin_headers, code="PAST", starts_at=past())

    res = client.get("/api/events", headers=user_headers)
    assert res.status_code == 200
    assert [e["code"] for e in res.json()] == ["SOON", "LATER"]


# ---- search --------------------------------------------------------------

def _seed_for_search(client, admin_headers):
    create(client, admin_headers, code="C1", name="Rock Night", venue="Mysore Palace", category="concert", price=800, starts_at=future(days=5))
    create(client, admin_headers, code="C2", name="PyCon India", venue="NIMHANS Bengaluru", category="conference", price=2500, starts_at=future(days=15))
    create(client, admin_headers, code="C3", name="IPL Final", venue="Chinnaswamy Stadium Bengaluru", category="sports", price=4000, starts_at=future(days=30))


def search(client, headers, **params):
    res = client.get("/api/events/search", params=params, headers=headers)
    assert res.status_code == 200
    return sorted(e["code"] for e in res.json())


def test_search_by_name_is_case_insensitive_partial(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, name="rock") == ["C1"]


def test_search_by_venue(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, venue="bengaluru") == ["C2", "C3"]


def test_search_by_category(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, category="sports") == ["C3"]


def test_search_by_price_range(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, min_price=1000, max_price=3000) == ["C2"]


def test_search_by_date_range(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, date_from=future(days=10), date_to=future(days=20)) == ["C2"]


def test_search_combines_filters(client, admin_headers, user_headers):
    _seed_for_search(client, admin_headers)
    assert search(client, user_headers, venue="bengaluru", max_price=3000) == ["C2"]


# ---- update / delete -----------------------------------------------------

def test_admin_updates_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.put(f"/api/events/{event_id}", json={"name": "Renamed", "price": 999}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Renamed"
    assert res.json()["price"] == 999
    assert res.json()["venue"] == "Palace Grounds, Bengaluru"  # untouched


def test_update_to_existing_code_is_rejected(client, admin_headers):
    create(client, admin_headers, code="A")
    b = create(client, admin_headers, code="B").json()["id"]
    res = client.put(f"/api/events/{b}", json={"code": "A"}, headers=admin_headers)
    assert res.status_code == 409


def test_update_keeping_own_code_is_allowed(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.put(f"/api/events/{event_id}", json={"code": "EVT-001", "name": "Same code"}, headers=admin_headers)
    assert res.status_code == 200


def test_update_unknown_event_returns_404(client, admin_headers):
    assert client.put("/api/events/999", json={"name": "x"}, headers=admin_headers).status_code == 404


def test_non_admin_cannot_update_or_delete(client, admin_headers, user_headers):
    event_id = create(client, admin_headers).json()["id"]
    assert client.put(f"/api/events/{event_id}", json={"name": "x"}, headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event_id}", headers=user_headers).status_code == 403


def test_admin_deletes_event(client, admin_headers, user_headers):
    event_id = create(client, admin_headers).json()["id"]
    assert client.delete(f"/api/events/{event_id}", headers=admin_headers).status_code == 204
    assert client.get("/api/events", headers=user_headers).json() == []
    assert client.delete(f"/api/events/{event_id}", headers=admin_headers).status_code == 404


# ---- add seats -----------------------------------------------------------

def test_admin_adds_seats(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["seats_available"] == 150


def test_add_seats_must_be_positive_whole_number(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    for bad in (0, -5, 2.5, "ten"):
        res = client.post(f"/api/events/{event_id}/add-seats", json={"seats": bad}, headers=admin_headers)
        assert res.status_code == 422, bad


def test_non_admin_cannot_add_seats(client, admin_headers, user_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 5}, headers=user_headers)
    assert res.status_code == 403


def test_timezone_aware_start_time_is_stored_in_utc(client, admin_headers):
    res = create(client, admin_headers, starts_at="2030-01-15T19:30:00+05:30")
    assert res.json()["starts_at"].startswith("2030-01-15T14:00:00")


def test_expired_token_is_rejected(client):
    import jwt
    from datetime import datetime, timedelta, timezone
    from app.config import JWT_ALGORITHM, JWT_SECRET

    token = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)}, JWT_SECRET, algorithm=JWT_ALGORITHM)
    assert client.get("/api/events", headers={"Authorization": f"Bearer {token}"}).status_code == 401

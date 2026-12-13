"""Small helpers to build request payloads in tests."""
from datetime import datetime, timedelta


def future(days=10, hour=19):
    return (datetime.utcnow() + timedelta(days=days)).replace(hour=hour, minute=0, second=0, microsecond=0).isoformat()


def event_payload(**overrides):
    data = {
        "code": "EVT-001",
        "name": "Arijit Singh Live",
        "venue": "Palace Grounds, Bengaluru",
        "category": "concert",
        "starts_at": future(),
        "price": 1500.0,
        "seats_available": 100,
    }
    data.update(overrides)
    return data

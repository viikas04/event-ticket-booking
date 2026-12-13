"""Business logic for events, kept separate from HTTP concerns."""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Event, utcnow
from app.schemas import EventCreate, EventUpdate
from app.services.errors import Conflict, NotFound


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFound(f"Event {event_id} not found")
    return event


def _ensure_code_free(db: Session, code: str, exclude_id: int | None = None) -> None:
    query = select(Event.id).where(func.upper(Event.code) == code.upper())
    if exclude_id is not None:
        query = query.where(Event.id != exclude_id)
    if db.scalar(query) is not None:
        raise Conflict(f"Event code '{code}' already exists")


def create_event(db: Session, data: EventCreate) -> Event:
    _ensure_code_free(db, data.code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if "code" in changes:
        _ensure_code_free(db, changes["code"], exclude_id=event.id)
    for field, value in changes.items():
        setattr(event, field, value)
    db.commit()
    return event


def delete_event(db: Session, event_id: int) -> None:
    db.delete(get_event(db, event_id))
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event(db, event_id)
    event.seats_available += seats
    db.commit()
    return event


def search_events(
    db: Session,
    *,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[Event]:
    """Upcoming events matching every filter that was given, soonest first."""
    query = select(Event).where(Event.starts_at > utcnow())
    if name:
        query = query.where(Event.name.ilike(f"%{name}%"))
    if venue:
        query = query.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        query = query.where(Event.category == category)
    if date_from:
        query = query.where(Event.starts_at >= date_from)
    if date_to:
        query = query.where(Event.starts_at <= date_to)
    if min_price is not None:
        query = query.where(Event.price >= min_price)
    if max_price is not None:
        query = query.where(Event.price <= max_price)
    return list(db.scalars(query.order_by(Event.starts_at)))

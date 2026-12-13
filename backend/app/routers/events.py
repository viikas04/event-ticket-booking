"""Event endpoints. Reading needs a logged-in user; writing needs an admin."""
from datetime import datetime

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.schemas import AddSeats, Category, EventCreate, EventOut, EventUpdate, to_naive_utc
from app.services import event_service

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventOut])
def list_upcoming(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return event_service.search_events(db)


@router.get("/search", response_model=list[EventOut])
def search(
    name: str | None = None,
    venue: str | None = None,
    category: Category | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        date_from=to_naive_utc(date_from) if date_from else None,
        date_to=to_naive_utc(date_to) if date_to else None,
        min_price=min_price,
        max_price=max_price,
    )


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create(payload: EventCreate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.create_event(db, payload)


@router.put("/{event_id}", response_model=EventOut)
def update(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.update_event(db, event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(event_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    event_service.delete_event(db, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, payload: AddSeats, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.add_seats(db, event_id, payload.seats)

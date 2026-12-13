"""Booking endpoints (all require a logged-in user)."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BookingCreate, BookingOut
from app.services import booking_service

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book(event_id: int, payload: BookingCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return booking_service.book_tickets(db, user, event_id, payload.tickets)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return booking_service.list_user_bookings(db, user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return booking_service.cancel_booking(db, user, booking_id)

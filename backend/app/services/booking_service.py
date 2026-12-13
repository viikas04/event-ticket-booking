"""Business logic for booking and cancelling tickets."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Booking, Event, User, utcnow
from app.services.errors import DomainError, Forbidden, NotFound
from app.services.event_service import get_event

CONFIRMED = "confirmed"
CANCELLED = "cancelled"


def book_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    event = get_event(db, event_id)
    if event.starts_at <= utcnow():
        raise DomainError("This event has already started and can no longer be booked")
    if tickets > event.seats_available:
        raise DomainError(f"Only {event.seats_available} seat(s) left for this event")

    # Decrement atomically so two simultaneous bookings can't oversell the event.
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount != 1:
        db.rollback()
        raise DomainError("Not enough seats left for this event")

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=tickets,
        total_price=round(event.price * tickets, 2),
        status=CONFIRMED,
    )
    db.add(booking)
    db.commit()
    db.refresh(event)
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())
    return list(db.scalars(query))


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise NotFound(f"Booking {booking_id} not found")
    if booking.user_id != user.id:
        raise Forbidden("You can only cancel your own bookings")
    if booking.status == CANCELLED:
        raise DomainError("This booking is already cancelled")
    if booking.event.starts_at <= utcnow():
        raise DomainError("The event has already started, so this booking can no longer be cancelled")

    booking.status = CANCELLED
    booking.event.seats_available += booking.tickets
    db.commit()
    return booking

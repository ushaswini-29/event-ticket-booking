from typing import Any

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..errors import ServiceError
from ..models import Booking, Event, User
from ..timeutil import utcnow
from .event_service import parse_positive_int


def book_tickets(db: Session, user: User, event_id: int, tickets: Any) -> Booking:
    event = db.get(Event, event_id)
    if event is None:
        raise ServiceError(404, "Event not found")
    count = parse_positive_int(tickets, "tickets")
    if event.starts_at <= utcnow():
        raise ServiceError(400, "This event has already started and cannot be booked")
    if event.seats_available == 0:
        raise ServiceError(400, "This event is sold out")
    if count > event.seats_available:
        raise ServiceError(400, f"Only {event.seats_available} seat(s) available")

    # Atomic decrement guards against two users booking the last seats at once.
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.seats_available >= count)
        .values(seats_available=Event.seats_available - count)
    )
    if result.rowcount == 0:
        db.rollback()
        raise ServiceError(400, "Not enough seats available")

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=count,
        total_price=round(event.price * count, 2),
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    stmt = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())
    return list(db.scalars(stmt))


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise ServiceError(404, "Booking not found")
    if booking.user_id != user.id:
        raise ServiceError(403, "You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise ServiceError(400, "Booking is already cancelled")
    if booking.event.starts_at <= utcnow():
        raise ServiceError(400, "Cannot cancel a booking after the event has started")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    booking.status = "cancelled"
    db.commit()
    return booking

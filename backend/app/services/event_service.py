from datetime import datetime
from typing import Any, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..errors import ServiceError
from ..models import Event
from ..schemas import EventCreate, EventUpdate
from ..timeutil import to_naive_utc, utcnow


def _get_or_404(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise ServiceError(404, "Event not found")
    return event


def _ensure_code_free(db: Session, code: str, ignore_id: Optional[int] = None) -> None:
    existing = db.scalar(select(Event).where(Event.code == code))
    if existing is not None and existing.id != ignore_id:
        raise ServiceError(409, f"Event code '{code}' already exists")


def create_event(db: Session, data: EventCreate) -> Event:
    _ensure_code_free(db, data.code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = _get_or_404(db, event_id)
    changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    if "code" in changes:
        _ensure_code_free(db, changes["code"], ignore_id=event.id)
    for key, value in changes.items():
        setattr(event, key, value)
    db.commit()
    return event


def delete_event(db: Session, event_id: int) -> None:
    db.delete(_get_or_404(db, event_id))
    db.commit()


def list_upcoming(db: Session) -> list[Event]:
    stmt = select(Event).where(Event.starts_at > utcnow()).order_by(Event.starts_at)
    return list(db.scalars(stmt))


def search_events(
    db: Session,
    q: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> list[Event]:
    """Filter events. Without date_from, only upcoming events are returned."""
    stmt = select(Event)
    if q:
        stmt = stmt.where(Event.name.ilike(f"%{q.strip()}%"))
    if venue:
        stmt = stmt.where(Event.venue.ilike(f"%{venue.strip()}%"))
    if category:
        stmt = stmt.where(func.lower(Event.category) == category.strip().lower())
    start = to_naive_utc(date_from) if date_from else utcnow()
    stmt = stmt.where(Event.starts_at >= start) if date_from else stmt.where(Event.starts_at > start)
    if date_to:
        stmt = stmt.where(Event.starts_at <= to_naive_utc(date_to))
    if min_price is not None:
        stmt = stmt.where(Event.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Event.price <= max_price)
    return list(db.scalars(stmt.order_by(Event.starts_at)))


def parse_positive_int(value: Any, field: str) -> int:
    """Whole number >= 1, else a clear 400 error (bools and floats rejected)."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ServiceError(400, f"{field} must be a whole number of at least 1")
    return value


def add_seats(db: Session, event_id: int, seats: Any) -> Event:
    count = parse_positive_int(seats, "seats")
    event = _get_or_404(db, event_id)
    event.seats_available += count
    db.commit()
    return event

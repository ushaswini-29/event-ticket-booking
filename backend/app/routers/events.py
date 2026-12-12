from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_admin
from ..schemas import EventCreate, EventOut, EventUpdate, SeatsIn
from ..services import event_service

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=201)
def create_event(data: EventCreate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.create_event(db, data)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return event_service.list_upcoming(db)


# NOTE: declared before "/{event_id}" routes so "search" is never read as an id.
@router.get("/search", response_model=list[EventOut])
def search_events(
    q: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    return event_service.search_events(db, q, venue, category, date_from, date_to, min_price, max_price)


@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.update_event(db, event_id, data)


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, data: SeatsIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    return event_service.add_seats(db, event_id, data.seats)

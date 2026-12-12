from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..schemas import BookIn, BookingOut
from ..services import booking_service

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book(event_id: int, data: BookIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return booking_service.book_tickets(db, user, event_id, data.tickets)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return booking_service.list_user_bookings(db, user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return booking_service.cancel_booking(db, user, booking_id)

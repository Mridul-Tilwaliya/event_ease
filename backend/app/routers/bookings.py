import random
import string
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..models import Booking, Event, User
from ..schemas import BookingCreate, BookingOut


router = APIRouter()


def generate_booking_id(now: datetime) -> str:
    month = now.strftime("%b").upper()
    year = now.strftime("%Y")
    rand = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
    return f"BKG-{month}{year}-{rand}"


def can_cancel(event_date) -> bool:
    return event_date > datetime.utcnow().date()


@router.get("/", response_model=List[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Booking).filter(Booking.user_id == user.id).order_by(Booking.created_at.desc()).all()


@router.post("/", response_model=BookingOut)
def create_booking(payload: BookingCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event = db.query(Event).filter(Event.id == payload.event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    # One booking per user per event
    existing = (
        db.query(Booking)
        .filter(Booking.user_id == user.id, Booking.event_id == event.id, Booking.cancelled_at.is_(None))
        .first()
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already booked this event")

    # Capacity check (count active bookings)
    active_count = (
        db.query(Booking)
        .filter(Booking.event_id == event.id, Booking.cancelled_at.is_(None))
        .count()
    )
    if active_count >= event.capacity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Event at full capacity")

    now = datetime.utcnow()
    booking = Booking(
        booking_id=generate_booking_id(now),
        user_id=user.id,
        event_id=event.id,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    # Logging middleware responsibility: simulated here via request.state
    # In real middleware, we'd persist logs, but requirement is to log each new booking with user ID + timestamp
    request.state.last_booking_log = {"user_id": user.id, "timestamp": now.isoformat()}

    return booking


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = db.query(Booking).filter(Booking.booking_id == booking_id, Booking.user_id == user.id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking.cancelled_at is not None:
        return booking
    event = db.query(Event).filter(Event.id == booking.event_id).first()
    if not can_cancel(event.date):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot cancel after event start")
    booking.cancelled_at = datetime.utcnow()
    db.commit()
    db.refresh(booking)
    return booking



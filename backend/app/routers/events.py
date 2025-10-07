from datetime import date as date_type, datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import require_admin, get_current_user
from ..models import Event, Booking, User
from ..schemas import EventCreate, EventUpdate, EventOut


router = APIRouter()


def compute_status(event_date: date_type) -> str:
    today = datetime.utcnow().date()
    if event_date > today:
        return "Upcoming"
    if event_date == today:
        return "Ongoing"
    return "Completed"


def remaining_capacity(db: Session, event: Event) -> int:
    active_bookings = (
        db.query(Booking)
        .filter(Booking.event_id == event.id, Booking.cancelled_at.is_(None))
        .count()
    )
    return max(event.capacity - active_bookings, 0)


@router.get("/", response_model=List[EventOut])
def list_events(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    events = db.query(Event).order_by(Event.date.asc()).all()
    result: List[EventOut] = []
    for e in events:
        result.append(
            EventOut(
                id=e.id,
                title=e.title,
                description=e.description,
                date=e.date,
                date_formatted=e.date.strftime("%d-%b-%Y"),
                location=e.location,
                capacity=e.capacity,
                remaining_capacity=remaining_capacity(db, e),
                status=compute_status(e.date),
            )
        )
    return result


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    e = db.query(Event).filter(Event.id == event_id).first()
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return EventOut(
        id=e.id,
        title=e.title,
        description=e.description,
        date=e.date,
        date_formatted=e.date.strftime("%d-%b-%Y"),
        location=e.location,
        capacity=e.capacity,
        remaining_capacity=remaining_capacity(db, e),
        status=compute_status(e.date),
    )


@router.post("/", response_model=EventOut)
def create_event(event_in: EventCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    e = Event(**event_in.model_dump())
    db.add(e)
    db.commit()
    db.refresh(e)
    return EventOut(
        id=e.id,
        title=e.title,
        description=e.description,
        date=e.date,
        date_formatted=e.date.strftime("%d-%b-%Y"),
        location=e.location,
        capacity=e.capacity,
        remaining_capacity=remaining_capacity(db, e),
        status=compute_status(e.date),
    )


@router.patch("/{event_id}", response_model=EventOut)
def update_event(event_id: int, event_in: EventUpdate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    e = db.query(Event).filter(Event.id == event_id).first()
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    for field, value in event_in.model_dump(exclude_unset=True).items():
        setattr(e, field, value)
    db.commit()
    db.refresh(e)
    return EventOut(
        id=e.id,
        title=e.title,
        description=e.description,
        date=e.date,
        date_formatted=e.date.strftime("%d-%b-%Y"),
        location=e.location,
        capacity=e.capacity,
        remaining_capacity=remaining_capacity(db, e),
        status=compute_status(e.date),
    )


@router.delete("/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    e = db.query(Event).filter(Event.id == event_id).first()
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    db.delete(e)
    db.commit()
    return {"deleted": True}



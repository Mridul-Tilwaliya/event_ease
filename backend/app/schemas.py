from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


# Shared utils
def format_dd_mmm_yyyy(d: date) -> str:
    return d.strftime("%d-%b-%Y")


# Auth
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int
    is_admin: bool

    class Config:
        from_attributes = True


# Events
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    date: date
    location: str
    capacity: int


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    date: Optional[date] = None
    location: Optional[str] = None
    capacity: Optional[int] = None


class EventOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    date: date
    date_formatted: str
    location: str
    capacity: int
    remaining_capacity: int
    status: str

    class Config:
        from_attributes = True


# Bookings
class BookingCreate(BaseModel):
    event_id: int


class BookingOut(BaseModel):
    id: int
    booking_id: str
    event_id: int
    user_id: int
    created_at: datetime
    cancelled_at: Optional[datetime]

    class Config:
        from_attributes = True



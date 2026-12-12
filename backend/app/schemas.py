from datetime import datetime
from typing import Any, Optional

from pydantic import (BaseModel, ConfigDict, Field, computed_field,
                      field_serializer, field_validator)

from .timeutil import to_naive_utc, utcnow

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


# ---------- Auth ----------
class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN)
    password: str = Field(min_length=6, max_length=128)


class LoginIn(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str


class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Events ----------
class EventBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("starts_at", check_fields=False)
    @classmethod
    def _normalise_date(cls, v):
        return to_naive_utc(v) if v is not None else v

    @field_validator("category", check_fields=False)
    @classmethod
    def _lower_category(cls, v):
        return v.lower() if v is not None else v


class EventCreate(EventBase):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=50)
    starts_at: datetime
    price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventUpdate(EventBase):
    code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    venue: Optional[str] = Field(default=None, min_length=1, max_length=150)
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    starts_at: Optional[datetime] = None
    price: Optional[float] = Field(default=None, ge=0)
    seats_available: Optional[int] = Field(default=None, ge=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: float
    seats_available: int

    @field_serializer("starts_at")
    def _ser_date(self, v: datetime) -> str:
        return v.isoformat() + "Z"  # stored as UTC


class SeatsIn(BaseModel):
    seats: Any = None  # validated in the service for a clear error


class BookIn(BaseModel):
    tickets: Any = None  # validated in the service for a clear error


# ---------- Bookings ----------
class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventOut

    @field_serializer("booked_at")
    def _ser_booked(self, v: datetime) -> str:
        return v.isoformat() + "Z"

    @computed_field
    @property
    def can_cancel(self) -> bool:
        return self.status == "confirmed" and self.event.starts_at > utcnow()

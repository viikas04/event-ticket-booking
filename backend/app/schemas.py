"""Pydantic request/response schemas."""
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---- events --------------------------------------------------------------

Category = Literal["concert", "conference", "sports", "theatre", "comedy", "other"]


def to_naive_utc(value: datetime) -> datetime:
    """Store every timestamp as naive UTC so comparisons are consistent."""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


class EventBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: Category
    starts_at: datetime
    price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("code")
    @classmethod
    def _normalise_code(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("starts_at")
    @classmethod
    def _utc(cls, v: datetime) -> datetime:
        return to_naive_utc(v)


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    """All fields optional: only the ones sent are changed."""
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: Category | None = None
    starts_at: datetime | None = None
    price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("code")
    @classmethod
    def _code(cls, v):
        return v.strip().upper() if v is not None else v

    @field_validator("starts_at")
    @classmethod
    def _starts(cls, v):
        return to_naive_utc(v) if v is not None else v


class EventOut(EventBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class AddSeats(BaseModel):
    seats: int = Field(gt=0)


# ---- bookings ------------------------------------------------------------
class BookingCreate(BaseModel):
    tickets: int = Field(ge=1, description="Whole number of tickets, at least 1")


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: Literal["confirmed", "cancelled"]
    event: EventSummary

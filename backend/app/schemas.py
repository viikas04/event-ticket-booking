"""Pydantic request/response schemas."""
from pydantic import BaseModel, ConfigDict, EmailStr, Field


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
from datetime import datetime, timezone  # noqa: E402
from typing import Literal  # noqa: E402

from pydantic import field_validator  # noqa: E402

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

    _normalise_code = field_validator("code")(lambda v: v.strip().upper())
    _utc = field_validator("starts_at")(to_naive_utc)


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

"""Validated ticket-booking request and confirmation schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.models.booking import BookingStatus


class BookingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tickets: StrictInt = Field(ge=1)


class BookingEventSummary(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    ticket_quantity: int
    total_price: Decimal
    created_at: datetime
    status: BookingStatus
    event: BookingEventSummary

    model_config = ConfigDict(from_attributes=True)

"""Booking-history response with live event metadata and cancellation eligibility."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.booking import BookingStatus


class BookingHistoryEvent(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookingHistoryResponse(BaseModel):
    id: int
    event_id: int
    event: BookingHistoryEvent
    ticket_quantity: int
    total_price: Decimal
    created_at: datetime
    status: BookingStatus
    can_cancel: bool

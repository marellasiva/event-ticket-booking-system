"""Booking cancellation confirmation schema."""

from pydantic import BaseModel

from app.models.booking import BookingStatus


class CancellationResponse(BaseModel):
    message: str
    booking_id: int
    status: BookingStatus
    seats_restored: int
    available_seats: int

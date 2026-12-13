"""Authenticated booking history and cancellation endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models import BookingStatus, User
from app.schemas.booking_history import BookingHistoryResponse
from app.services.bookings import get_user_bookings


router = APIRouter(tags=["Bookings"])


@router.get(
    "/me",
    response_model=list[BookingHistoryResponse],
    summary="Get the authenticated user's booking history",
)
def list_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BookingHistoryResponse]:
    """Return this user's bookings, retaining event details after soft deletion."""
    now = datetime.now(timezone.utc)
    bookings = get_user_bookings(db, user_id=current_user.id)
    return [
        BookingHistoryResponse(
            id=booking.id,
            event_id=booking.event_id,
            event=booking.event,
            ticket_quantity=booking.ticket_quantity,
            total_price=booking.total_price,
            created_at=booking.created_at,
            status=booking.status,
            can_cancel=(
                booking.status is BookingStatus.CONFIRMED
                and booking.event.starts_at > now
            ),
        )
        for booking in bookings
    ]

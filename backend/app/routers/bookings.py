"""Authenticated booking history and cancellation endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models import BookingStatus, User
from app.schemas.cancellation import CancellationResponse
from app.schemas.booking_history import BookingHistoryResponse
from app.services.bookings import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    BookingOwnershipError,
    CancellationEventStartedError,
    CancellationPersistenceError,
    cancel_user_booking,
    get_user_bookings,
)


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


@router.post(
    "/{booking_id}/cancel",
    response_model=CancellationResponse,
    summary="Cancel an owned booking before its event starts",
    responses={
        403: {"description": "The booking belongs to another user"},
        404: {"description": "Booking not found"},
        409: {"description": "Booking is already cancelled or the event has started"},
        500: {"description": "Cancellation transaction failed"},
    },
)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CancellationResponse:
    """Cancel only the JWT user's booking and restore seats exactly once."""
    try:
        result = cancel_user_booking(
            db,
            booking_id=booking_id,
            user_id=current_user.id,
        )
    except BookingNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        ) from None
    except BookingOwnershipError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only cancel your own bookings",
        ) from None
    except BookingAlreadyCancelledError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Booking is already cancelled",
        ) from None
    except CancellationEventStartedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has already started",
        ) from None
    except CancellationPersistenceError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Cancellation could not be completed; no changes were saved",
        ) from None

    return CancellationResponse(
        message="Booking cancelled successfully",
        booking_id=result.booking_id,
        status=BookingStatus.CANCELLED,
        seats_restored=result.ticket_quantity,
        available_seats=result.available_seats,
    )

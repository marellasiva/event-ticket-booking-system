"""Authenticated event browsing and administrator event-management routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin_user, get_current_user
from app.database import get_db
from app.models import Event, User
from app.schemas.bookings import BookingRequest, BookingResponse
from app.schemas.events import EventCreateRequest, EventResponse, EventUpdateRequest
from app.schemas.inventory import AddSeatsRequest
from app.schemas.search import EventSearchParams
from app.services.events import (
    DuplicateEventCodeError,
    EventNotFoundError,
    add_available_seats,
    create_event,
    get_upcoming_events,
    search_upcoming_events,
    soft_delete_event,
    update_event,
)
from app.services.bookings import (
    BookingPersistenceError,
    EventSoldOutError,
    EventStartedError,
    EventUnavailableError,
    InsufficientSeatsError,
    book_tickets,
)


router = APIRouter(tags=["Events"])


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an event (admin only)",
)
def add_event(
    request: EventCreateRequest,
    _administrator: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Event:
    try:
        return create_event(db, request.model_dump())
    except DuplicateEventCodeError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from None


@router.get(
    "",
    response_model=list[EventResponse],
    summary="List upcoming events",
)
def list_events(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Event]:
    return get_upcoming_events(db)


@router.get(
    "/search",
    response_model=list[EventResponse],
    summary="Search and filter upcoming events",
    description=(
        "Optional filters are combined together. Name and venue use case-insensitive partial "
        "matching; category is case-insensitive exact matching. Date limits include the full "
        "UTC calendar day. Blank values are ignored."
    ),
)
def search_events(
    filters: Annotated[EventSearchParams, Query()],
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Event]:
    """Search the database; the JWT dependency permits users and administrators."""
    if (
        filters.start_date is not None
        and filters.end_date is not None
        and filters.start_date > filters.end_date
    ):
        raise HTTPException(
            status_code=422,
            detail="start_date must be on or before end_date",
        )
    if (
        filters.min_price is not None
        and filters.max_price is not None
        and filters.min_price > filters.max_price
    ):
        raise HTTPException(
            status_code=422,
            detail="min_price must be less than or equal to max_price",
        )

    return search_upcoming_events(
        db,
        name=filters.name,
        venue=filters.venue,
        category=filters.category,
        start_date=filters.start_date,
        end_date=filters.end_date,
        min_price=filters.min_price,
        max_price=filters.max_price,
    )


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Book tickets for an event",
    responses={
        404: {"description": "Event not found"},
        409: {"description": "Event has started, is sold out, or has insufficient seats"},
        500: {"description": "Booking transaction failed"},
    },
)
def create_booking(
    event_id: int,
    request: BookingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    """Reserve tickets for the JWT user and return a persisted confirmation."""
    try:
        return book_tickets(
            db,
            user_id=current_user.id,
            event_id=event_id,
            tickets=request.tickets,
        )
    except EventUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from None
    except EventStartedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has already started",
        ) from None
    except EventSoldOutError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event is sold out",
        ) from None
    except InsufficientSeatsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Insufficient seats available",
        ) from None
    except BookingPersistenceError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Booking could not be completed; no changes were saved",
        ) from None


@router.put(
    "/{event_id}",
    response_model=EventResponse,
    summary="Update an event (admin only)",
)
def edit_event(
    event_id: int,
    request: EventUpdateRequest,
    _administrator: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Event:
    try:
        return update_event(db, event_id, request.model_dump(exclude_unset=True))
    except EventNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from None
    except DuplicateEventCodeError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from None


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove an event from availability (admin only)",
)
def remove_event(
    event_id: int,
    _administrator: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Response:
    try:
        soft_delete_event(db, event_id)
    except EventNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    summary="Add available seats (admin only)",
)
def add_seats(
    event_id: int,
    request: AddSeatsRequest,
    _administrator: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Event:
    try:
        return add_available_seats(db, event_id, request.seats)
    except EventNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from None

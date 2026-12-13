"""Authenticated event browsing and administrator event-management routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin_user, get_current_user
from app.database import get_db
from app.models import Event, User
from app.schemas.events import EventCreateRequest, EventResponse, EventUpdateRequest
from app.schemas.inventory import AddSeatsRequest
from app.services.events import (
    DuplicateEventCodeError,
    EventNotFoundError,
    add_available_seats,
    create_event,
    get_upcoming_events,
    soft_delete_event,
    update_event,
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

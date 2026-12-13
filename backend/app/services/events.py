"""Transactional event management operations."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Event


class DuplicateEventCodeError(Exception):
    """Raised when another active or retained event owns a code."""


class EventNotFoundError(Exception):
    """Raised when an event is missing or soft-deleted."""


def create_event(db: Session, values: dict[str, Any]) -> Event:
    """Insert an event and translate unique-code races into a domain error."""
    code = values["event_code"]
    if db.scalar(select(Event.id).where(Event.event_code == code)) is not None:
        raise DuplicateEventCodeError(code)

    event = Event(**values)
    db.add(event)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise DuplicateEventCodeError(code) from error
    db.refresh(event)
    return event


def get_upcoming_events(db: Session) -> list[Event]:
    """Return all active events that have not yet started, soonest first."""
    now = datetime.now(timezone.utc)
    statement = (
        select(Event)
        .where(Event.is_deleted.is_(False), Event.starts_at > now)
        .order_by(Event.starts_at.asc(), Event.id.asc())
    )
    return list(db.scalars(statement).all())


def update_event(db: Session, event_id: int, changes: dict[str, Any]) -> Event:
    """Update supplied event details without affecting existing booking records."""
    event = db.scalar(
        select(Event).where(Event.id == event_id, Event.is_deleted.is_(False))
    )
    if event is None:
        raise EventNotFoundError(event_id)

    new_code = changes.get("event_code")
    if new_code is not None:
        duplicate_id = db.scalar(
            select(Event.id).where(Event.event_code == new_code, Event.id != event_id)
        )
        if duplicate_id is not None:
            raise DuplicateEventCodeError(new_code)

    for field_name, value in changes.items():
        setattr(event, field_name, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise DuplicateEventCodeError(new_code or event.event_code) from error
    db.refresh(event)
    return event


def soft_delete_event(db: Session, event_id: int) -> None:
    """Hide an event without deleting rows referenced by booking history."""
    event = db.scalar(
        select(Event).where(Event.id == event_id, Event.is_deleted.is_(False))
    )
    if event is None:
        raise EventNotFoundError(event_id)

    event.is_deleted = True
    db.commit()


def add_available_seats(db: Session, event_id: int, seats: int) -> Event:
    """Atomically increment inventory; invalid or missing targets change nothing."""
    statement = (
        update(Event)
        .where(Event.id == event_id, Event.is_deleted.is_(False))
        .values(available_seats=Event.available_seats + seats)
        .execution_options(synchronize_session=False)
    )
    result = db.execute(statement)
    if result.rowcount != 1:
        db.rollback()
        raise EventNotFoundError(event_id)

    db.commit()
    event = db.get(Event, event_id)
    if event is None:
        raise EventNotFoundError(event_id)
    return event

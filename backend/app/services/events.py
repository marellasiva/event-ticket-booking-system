"""Transactional event management operations."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select, update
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


def _literal_contains(value: str) -> str:
    """Escape SQL LIKE metacharacters so search input is treated as text."""
    escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def search_upcoming_events(
    db: Session,
    *,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> list[Event]:
    """Apply optional AND-combined SQL filters to the upcoming active events."""
    now = datetime.now(timezone.utc)
    conditions = [Event.is_deleted.is_(False), Event.starts_at > now]

    if name:
        conditions.append(Event.name.ilike(_literal_contains(name), escape="\\"))
    if venue:
        conditions.append(Event.venue.ilike(_literal_contains(venue), escape="\\"))
    if category:
        conditions.append(func.lower(Event.category) == category.lower())
    if start_date is not None:
        start_boundary = datetime.combine(start_date, time.min, tzinfo=timezone.utc)
        conditions.append(Event.starts_at >= start_boundary)
    if end_date is not None:
        end_exclusive = datetime.combine(
            end_date + timedelta(days=1), time.min, tzinfo=timezone.utc
        )
        conditions.append(Event.starts_at < end_exclusive)
    if min_price is not None:
        conditions.append(Event.ticket_price >= min_price)
    if max_price is not None:
        conditions.append(Event.ticket_price <= max_price)

    statement = select(Event).where(*conditions).order_by(Event.starts_at.asc(), Event.id.asc())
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

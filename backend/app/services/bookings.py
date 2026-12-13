"""Atomic ticket-booking business operation."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.models import Booking, BookingStatus, Event


class BookingError(Exception):
    """Base class for expected booking-rule failures."""


class EventUnavailableError(BookingError):
    """Raised when an event does not exist or has been soft-deleted."""


class EventStartedError(BookingError):
    """Raised when an event has already started."""


class EventSoldOutError(BookingError):
    """Raised when no tickets remain for an event."""


class InsufficientSeatsError(BookingError):
    """Raised when the requested ticket count exceeds the remaining inventory."""


class BookingPersistenceError(Exception):
    """Raised when a database failure prevents an atomic booking from completing."""


def book_tickets(db: Session, *, user_id: int, event_id: int, tickets: int) -> Booking:
    """Atomically reserve seats and persist a booking with its price snapshot.

    The conditional UPDATE is SQLite's write-lock boundary: concurrent writers are
    serialized, and only a request whose quantity still fits can decrement inventory.
    The booking insert then commits in that same transaction.
    """
    now = datetime.now(timezone.utc)
    reserve_statement = (
        update(Event)
        .where(
            Event.id == event_id,
            Event.is_deleted.is_(False),
            Event.starts_at > now,
            Event.available_seats >= tickets,
        )
        .values(available_seats=Event.available_seats - tickets)
        .returning(Event)
        .execution_options(synchronize_session=False)
    )

    try:
        event = db.scalars(reserve_statement).one_or_none()
        if event is None:
            # Release the write attempt before classifying a no-match condition.
            db.rollback()
            existing_event = db.scalar(select(Event).where(Event.id == event_id))
            if existing_event is None or existing_event.is_deleted:
                raise EventUnavailableError(event_id)
            if existing_event.starts_at <= now:
                raise EventStartedError(event_id)
            if existing_event.available_seats == 0:
                raise EventSoldOutError(event_id)
            raise InsufficientSeatsError(event_id)

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            ticket_quantity=tickets,
            total_price=event.ticket_price * tickets,
            status=BookingStatus.CONFIRMED,
            event=event,
        )
        db.add(booking)
        db.commit()
        return booking
    except BookingError:
        db.rollback()
        raise
    except SQLAlchemyError as error:
        db.rollback()
        raise BookingPersistenceError from error


def get_user_bookings(db: Session, *, user_id: int) -> list[Booking]:
    """Return only a user's booking rows, newest first, with retained events loaded."""
    statement = (
        select(Booking)
        .options(joinedload(Booking.event))
        .where(Booking.user_id == user_id)
        .order_by(Booking.created_at.desc(), Booking.id.desc())
    )
    return list(db.scalars(statement).all())

"""Atomic ticket-booking business operation."""

from __future__ import annotations

from dataclasses import dataclass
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


class BookingNotFoundError(Exception):
    """Raised when a cancellation targets a missing booking."""


class BookingOwnershipError(Exception):
    """Raised when a user attempts to cancel another user's booking."""


class BookingAlreadyCancelledError(Exception):
    """Raised when a cancelled booking is submitted for cancellation again."""


class CancellationEventStartedError(Exception):
    """Raised when cancellation is requested at or after event start."""


class CancellationPersistenceError(Exception):
    """Raised when a cancellation transaction cannot be safely completed."""


@dataclass(frozen=True)
class CancellationResult:
    booking_id: int
    ticket_quantity: int
    available_seats: int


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


def cancel_user_booking(
    db: Session, *, booking_id: int, user_id: int
) -> CancellationResult:
    """Transition one owned confirmed booking and restore its seats atomically."""
    now = datetime.now(timezone.utc)
    cancel_statement = (
        update(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == user_id,
            Booking.status == BookingStatus.CONFIRMED,
            Booking.event_id.in_(
                select(Event.id).where(Event.starts_at > now)
            ),
        )
        .values(status=BookingStatus.CANCELLED)
        .returning(Booking.id, Booking.event_id, Booking.ticket_quantity)
        .execution_options(synchronize_session=False)
    )

    try:
        booking_row = db.execute(cancel_statement).one_or_none()
        if booking_row is None:
            db.rollback()
            booking = db.scalar(
                select(Booking)
                .options(joinedload(Booking.event))
                .where(Booking.id == booking_id)
            )
            if booking is None:
                raise BookingNotFoundError(booking_id)
            if booking.user_id != user_id:
                raise BookingOwnershipError(booking_id)
            if booking.status is BookingStatus.CANCELLED:
                raise BookingAlreadyCancelledError(booking_id)
            if booking.event.starts_at <= now:
                raise CancellationEventStartedError(booking_id)
            raise CancellationPersistenceError

        event_id = booking_row.event_id
        tickets = booking_row.ticket_quantity
        restore_statement = (
            update(Event)
            .where(Event.id == event_id)
            .values(available_seats=Event.available_seats + tickets)
            .returning(Event.available_seats)
            .execution_options(synchronize_session=False)
        )
        available_seats = db.execute(restore_statement).scalar_one_or_none()
        if available_seats is None:
            raise CancellationPersistenceError

        db.commit()
        return CancellationResult(
            booking_id=booking_id,
            ticket_quantity=tickets,
            available_seats=available_seats,
        )
    except (
        BookingNotFoundError,
        BookingOwnershipError,
        BookingAlreadyCancelledError,
        CancellationEventStartedError,
        CancellationPersistenceError,
    ):
        db.rollback()
        raise
    except SQLAlchemyError as error:
        db.rollback()
        raise CancellationPersistenceError from error

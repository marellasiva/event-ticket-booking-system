from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Event, User, UserRole


def make_user(email: str = "sam@example.com") -> User:
    return User(full_name="Sam Rivera", email=email, password_hash="argon2-hash")


def make_event(code: str = "EVT-2030-001") -> Event:
    return Event(
        event_code=code,
        name="Jazz in the Park",
        venue="Riverside Stage",
        category="Music",
        starts_at=datetime(2030, 7, 18, 19, 30, tzinfo=timezone.utc),
        ticket_price=Decimal("12.35"),
        available_seats=80,
    )


def test_user_persists_role_and_booking_relationship(db_session: Session) -> None:
    user = make_user()
    db_session.add(user)
    db_session.flush()

    event = make_event()
    db_session.add(event)
    db_session.flush()
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        ticket_quantity=3,
        total_price=Decimal("37.05"),
    )
    db_session.add(booking)
    db_session.commit()
    db_session.expire_all()

    persisted_user = db_session.get(User, user.id)
    assert persisted_user is not None
    assert persisted_user.role is UserRole.USER
    assert persisted_user.bookings[0].event.name == "Jazz in the Park"
    assert event.bookings[0].user.email == "sam@example.com"
    assert booking.status is BookingStatus.CONFIRMED


def test_user_email_must_be_unique(db_session: Session) -> None:
    db_session.add_all([make_user(), make_user()])

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_code_must_be_unique(db_session: Session) -> None:
    db_session.add_all([make_event(), make_event()])

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_money_is_exact_and_start_time_round_trips_as_utc(db_session: Session) -> None:
    original_time = datetime(2030, 7, 18, 22, 30, tzinfo=timezone(timedelta(hours=3)))
    event = make_event()
    event.starts_at = original_time
    db_session.add(event)
    db_session.commit()
    db_session.expire_all()

    persisted_event = db_session.get(Event, event.id)
    assert persisted_event is not None
    assert persisted_event.ticket_price == Decimal("12.35")
    assert persisted_event.starts_at == datetime(2030, 7, 18, 19, 30, tzinfo=timezone.utc)
    assert persisted_event.starts_at.utcoffset() == timedelta(0)


def test_booking_money_quantity_and_timestamps_are_persisted(db_session: Session) -> None:
    user = make_user()
    event = make_event()
    db_session.add_all([user, event])
    db_session.flush()
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        ticket_quantity=3,
        total_price=Decimal("37.05"),
    )
    db_session.add(booking)
    db_session.commit()
    db_session.expire_all()

    persisted_booking = db_session.get(Booking, booking.id)
    assert persisted_booking is not None
    assert persisted_booking.ticket_quantity == 3
    assert persisted_booking.total_price == Decimal("37.05")
    assert persisted_booking.status is BookingStatus.CONFIRMED
    assert persisted_booking.created_at.tzinfo is not None
    assert persisted_booking.created_at.utcoffset() == timedelta(0)


@pytest.mark.parametrize("quantity", [0, -1, 1.5])
def test_booking_quantity_must_be_a_positive_whole_number(
    db_session: Session, quantity: int | float
) -> None:
    user = make_user()
    event = make_event()
    db_session.add_all([user, event])
    db_session.flush()
    db_session.add(
        Booking(
            user_id=user.id,
            event_id=event.id,
            ticket_quantity=quantity,
            total_price=Decimal("0.00"),
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_foreign_keys_reject_booking_for_missing_user(db_session: Session) -> None:
    event = make_event()
    db_session.add(event)
    db_session.flush()
    db_session.add(
        Booking(
            user_id=999999,
            event_id=event.id,
            ticket_quantity=1,
            total_price=event.ticket_price,
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_seat_count_cannot_be_negative(db_session: Session) -> None:
    event = make_event()
    event.available_seats = -1
    db_session.add(event)

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_naive_event_datetime_is_rejected(db_session: Session) -> None:
    event = make_event()
    event.starts_at = datetime(2030, 7, 18, 19, 30)
    db_session.add(event)

    with pytest.raises(StatementError) as error:
        db_session.commit()
    assert isinstance(error.value.orig, ValueError)

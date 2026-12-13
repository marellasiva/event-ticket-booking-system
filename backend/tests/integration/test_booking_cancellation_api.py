from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier
from typing import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.database import build_session_factory, get_db
from app.main import create_app
from app.models import Booking, BookingStatus, Event, User, UserRole


@pytest.fixture
def cancellation_client(test_engine) -> Iterator[TestClient]:
    session_factory = build_session_factory(test_engine)
    app = create_app(initialize_schema=False)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def owner(db_session: Session) -> User:
    user = User(
        full_name="Cancellation Owner",
        email="cancellation-owner@example.com",
        password_hash="test-only-not-used-for-login",
        role=UserRole.USER,
    )
    db_session.add(user)
    db_session.commit()
    return user


def add_user(db_session: Session, *, email: str, role: UserRole = UserRole.USER) -> User:
    user = User(
        full_name="Other Cancellation User",
        email=email,
        password_hash="test-only-not-used-for-login",
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    return user


def auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def add_event(
    db_session: Session,
    *,
    seats: int = 3,
    starts_at: datetime | None = None,
    is_deleted: bool = False,
) -> Event:
    event = Event(
        event_code=f"CANCEL-{datetime.now(timezone.utc).timestamp()}-{seats}",
        name="Cancellation Concert",
        venue="Cancel Theater",
        category="Music",
        starts_at=starts_at or datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("15.50"),
        available_seats=seats,
        is_deleted=is_deleted,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def add_booking(
    db_session: Session,
    user: User,
    event: Event,
    *,
    tickets: int = 2,
    total: Decimal = Decimal("31.00"),
    status: BookingStatus = BookingStatus.CONFIRMED,
) -> Booking:
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        ticket_quantity=tickets,
        total_price=total,
        status=status,
    )
    db_session.add(booking)
    db_session.commit()
    db_session.refresh(booking)
    return booking


def cancel(client: TestClient, booking_id: int, user: User):
    return client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=auth(user),
    )


def assert_unchanged(db_session: Session, booking: Booking, event: Event, seats: int) -> None:
    db_session.expire_all()
    persisted_booking = db_session.get(Booking, booking.id)
    persisted_event = db_session.get(Event, event.id)
    assert persisted_booking.status is BookingStatus.CONFIRMED
    assert persisted_event.available_seats == seats


def test_owner_can_cancel_and_restore_exact_inventory(
    cancellation_client: TestClient, db_session: Session, owner: User
) -> None:
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event, tickets=2, total=Decimal("31.00"))

    response = cancel(cancellation_client, booking.id, owner)
    db_session.expire_all()
    persisted_booking = db_session.get(Booking, booking.id)
    persisted_event = db_session.get(Event, event.id)

    assert response.status_code == 200
    assert response.json()["booking_id"] == booking.id
    assert response.json()["status"] == "cancelled"
    assert response.json()["seats_restored"] == 2
    assert response.json()["available_seats"] == 6
    assert persisted_booking is not None
    assert persisted_booking.status is BookingStatus.CANCELLED
    assert persisted_booking.total_price == Decimal("31.00")
    assert persisted_event is not None and persisted_event.available_seats == 6
    assert db_session.query(Booking).count() == 1


def test_another_user_cannot_cancel_booking(
    cancellation_client: TestClient, db_session: Session, owner: User
) -> None:
    other_user = add_user(db_session, email="not-owner@example.com")
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event)

    response = cancel(cancellation_client, booking.id, other_user)

    assert response.status_code == 403
    assert_unchanged(db_session, booking, event, 4)


def test_admin_cannot_cancel_another_users_booking(
    cancellation_client: TestClient, db_session: Session, owner: User
) -> None:
    administrator = add_user(
        db_session, email="cancel-admin@example.com", role=UserRole.ADMIN
    )
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event)

    response = cancel(cancellation_client, booking.id, administrator)

    assert response.status_code == 403
    assert_unchanged(db_session, booking, event, 4)


def test_nonexistent_booking_returns_not_found(
    cancellation_client: TestClient, owner: User
) -> None:
    response = cancel(cancellation_client, 999999, owner)

    assert response.status_code == 404


def test_already_cancelled_booking_is_rejected_without_restoring_twice(
    cancellation_client: TestClient, db_session: Session, owner: User
) -> None:
    event = add_event(db_session, seats=5)
    booking = add_booking(db_session, owner, event, status=BookingStatus.CANCELLED)

    response = cancel(cancellation_client, booking.id, owner)

    assert response.status_code == 409
    assert response.json()["detail"] == "Booking is already cancelled"
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 5
    assert db_session.get(Booking, booking.id).status is BookingStatus.CANCELLED


@pytest.mark.parametrize("offset", [timedelta(days=-1), timedelta(minutes=-1)])
def test_started_or_past_event_booking_cannot_be_cancelled(
    cancellation_client: TestClient,
    db_session: Session,
    owner: User,
    offset: timedelta,
) -> None:
    event = add_event(db_session, seats=4, starts_at=datetime.now(timezone.utc) + offset)
    booking = add_booking(db_session, owner, event)

    response = cancel(cancellation_client, booking.id, owner)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert_unchanged(db_session, booking, event, 4)


def test_cancellation_exactly_at_event_start_is_rejected(
    cancellation_client: TestClient,
    db_session: Session,
    owner: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_now = datetime(2035, 6, 15, 20, 0, tzinfo=timezone.utc)
    event = add_event(db_session, seats=4, starts_at=fixed_now)
    booking = add_booking(db_session, owner, event)

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now if tz is not None else fixed_now.replace(tzinfo=None)

    monkeypatch.setattr("app.services.bookings.datetime", FrozenDateTime)
    response = cancel(cancellation_client, booking.id, owner)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert_unchanged(db_session, booking, event, 4)


@pytest.mark.parametrize("authorization", [None, "Bearer invalid-cancel-token"])
def test_cancellation_requires_valid_authentication(
    cancellation_client: TestClient,
    db_session: Session,
    owner: User,
    authorization: str | None,
) -> None:
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event)
    headers = {} if authorization is None else {"Authorization": authorization}

    response = cancellation_client.post(
        f"/api/bookings/{booking.id}/cancel", headers=headers
    )

    assert response.status_code == 401
    assert_unchanged(db_session, booking, event, 4)


def test_failed_cancellation_transaction_rolls_back_status_and_inventory(
    cancellation_client: TestClient,
    db_session: Session,
    owner: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event)

    def fail_commit(_session: Session) -> None:
        raise SQLAlchemyError("simulated cancellation database failure")

    monkeypatch.setattr(Session, "commit", fail_commit)
    response = cancel(cancellation_client, booking.id, owner)
    monkeypatch.undo()

    assert response.status_code == 500
    assert response.json()["detail"] == "Cancellation could not be completed; no changes were saved"
    assert_unchanged(db_session, booking, event, 4)


def test_concurrent_cancellation_restores_inventory_only_once(
    cancellation_client: TestClient, db_session: Session, owner: User
) -> None:
    event = add_event(db_session, seats=4)
    booking = add_booking(db_session, owner, event, tickets=2)
    barrier = Barrier(2)

    def request_cancel(_: int):
        barrier.wait(timeout=5)
        return cancel(cancellation_client, booking.id, owner)

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(request_cancel, range(2)))

    assert sorted(response.status_code for response in responses) == [200, 409]
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 6
    persisted_booking = db_session.get(Booking, booking.id)
    assert persisted_booking.status is BookingStatus.CANCELLED
    assert persisted_booking.total_price == Decimal("31.00")
    assert db_session.query(Booking).count() == 1

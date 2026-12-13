from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.database import build_session_factory, get_db
from app.main import create_app
from app.models import Booking, BookingStatus, Event, User, UserRole


@pytest.fixture
def booking_history_client(test_engine) -> Iterator[TestClient]:
    session_factory = build_session_factory(test_engine)
    app = create_app(initialize_schema=False)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def history_user(db_session: Session) -> User:
    user = User(
        full_name="History Owner",
        email="history-owner@example.com",
        password_hash="test-only-not-used-for-login",
        role=UserRole.USER,
    )
    db_session.add(user)
    db_session.commit()
    return user


def auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def add_event(
    db_session: Session,
    *,
    code: str,
    starts_at: datetime | None = None,
    is_deleted: bool = False,
) -> Event:
    event = Event(
        event_code=code,
        name=f"{code} Show",
        venue="History Theater",
        category="Music",
        starts_at=starts_at or datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("20.00"),
        available_seats=10,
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
    status: BookingStatus = BookingStatus.CONFIRMED,
    total: Decimal = Decimal("40.00"),
    booked_at: datetime | None = None,
) -> Booking:
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        ticket_quantity=2,
        total_price=total,
        created_at=booked_at or datetime.now(timezone.utc),
        status=status,
    )
    db_session.add(booking)
    db_session.commit()
    db_session.refresh(booking)
    return booking


def test_user_can_get_own_booking_history_with_complete_details(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    event = add_event(db_session, code="HISTORY-DETAILS")
    booking = add_booking(db_session, history_user, event)

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert len(response.json()) == 1
    item = response.json()[0]
    assert item["id"] == booking.id
    assert item["event_id"] == event.id
    assert item["event"]["event_code"] == "HISTORY-DETAILS"
    assert item["event"]["name"] == "HISTORY-DETAILS Show"
    assert item["event"]["venue"] == "History Theater"
    assert item["event"]["category"] == "Music"
    event_time = datetime.fromisoformat(item["event"]["starts_at"].replace("Z", "+00:00"))
    assert event_time.utcoffset() == timedelta(0)
    assert item["ticket_quantity"] == 2
    assert item["total_price"] == "40.00"
    assert item["status"] == "confirmed"
    assert item["can_cancel"] is True
    booking_time = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
    assert booking_time.utcoffset() == timedelta(0)


def test_history_is_isolated_to_authenticated_user(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    other_user = User(
        full_name="Other Buyer",
        email="other-buyer@example.com",
        password_hash="test-only-not-used-for-login",
    )
    db_session.add(other_user)
    db_session.commit()
    own_event = add_event(db_session, code="OWN-BOOKING")
    other_event = add_event(db_session, code="OTHER-BOOKING")
    own_booking = add_booking(db_session, history_user, own_event)
    add_booking(db_session, other_user, other_event)

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [own_booking.id]
    assert response.json()[0]["event"]["event_code"] == "OWN-BOOKING"


def test_history_includes_confirmed_and_cancelled_bookings(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    confirmed_event = add_event(db_session, code="CONFIRMED-HISTORY")
    cancelled_event = add_event(db_session, code="CANCELLED-HISTORY")
    add_booking(db_session, history_user, confirmed_event, status=BookingStatus.CONFIRMED)
    add_booking(db_session, history_user, cancelled_event, status=BookingStatus.CANCELLED)

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert {item["status"] for item in response.json()} == {"confirmed", "cancelled"}


def test_empty_history_returns_empty_list(
    booking_history_client: TestClient, history_user: User
) -> None:
    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert response.json() == []


def test_history_is_ordered_newest_booking_first(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    event = add_event(db_session, code="ORDER-HISTORY")
    older = add_booking(
        db_session,
        history_user,
        event,
        booked_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )
    newer = add_booking(
        db_session,
        history_user,
        event,
        booked_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
    )

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [newer.id, older.id]


def test_history_is_preserved_when_event_is_updated_and_soft_deleted(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    event = add_event(db_session, code="HISTORY-PRESERVE")
    booking = add_booking(db_session, history_user, event, total=Decimal("40.00"))
    event.name = "Updated Show Name"
    event.is_deleted = True
    db_session.commit()

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert len(response.json()) == 1
    item = response.json()[0]
    assert item["id"] == booking.id
    assert item["event"]["name"] == "Updated Show Name"
    assert item["total_price"] == "40.00"
    assert item["can_cancel"] is True


def test_cancelled_booking_is_not_eligible_for_cancellation(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    event = add_event(db_session, code="ALREADY-CANCELLED")
    add_booking(db_session, history_user, event, status=BookingStatus.CANCELLED)

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert response.json()[0]["can_cancel"] is False


def test_started_event_booking_is_not_eligible_for_cancellation(
    booking_history_client: TestClient, db_session: Session, history_user: User
) -> None:
    event = add_event(
        db_session,
        code="STARTED-HISTORY",
        starts_at=datetime.now(timezone.utc) - timedelta(minutes=1),
    )
    add_booking(db_session, history_user, event)

    response = booking_history_client.get("/api/bookings/me", headers=auth(history_user))

    assert response.status_code == 200
    assert response.json()[0]["can_cancel"] is False


@pytest.mark.parametrize(
    "authorization",
    [None, "Bearer invalid-history-token"],
)
def test_history_requires_valid_authentication(
    booking_history_client: TestClient, authorization: str | None
) -> None:
    headers = {} if authorization is None else {"Authorization": authorization}

    response = booking_history_client.get("/api/bookings/me", headers=headers)

    assert response.status_code == 401

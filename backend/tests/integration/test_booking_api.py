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

from app.core.security import create_access_token, decode_access_token
from app.database import build_session_factory, get_db
from app.main import create_app
from app.models import Booking, BookingStatus, Event, User, UserRole


@pytest.fixture
def booking_client(test_engine) -> Iterator[TestClient]:
    session_factory = build_session_factory(test_engine)
    app = create_app(initialize_schema=False)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_token(db_session: Session) -> str:
    user = User(
        full_name="Ticket Buyer",
        email="ticket-buyer@example.com",
        password_hash="test-only-not-used-for-login",
        role=UserRole.USER,
    )
    db_session.add(user)
    db_session.commit()
    return create_access_token(user.id)


def create_user_token(db_session: Session, *, email: str, role: UserRole) -> str:
    user = User(
        full_name="Booking Test Account",
        email=email,
        password_hash="test-only-not-used-for-login",
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    return create_access_token(user.id)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def add_event(
    db_session: Session,
    *,
    seats: int = 10,
    price: Decimal = Decimal("12.35"),
    starts_at: datetime | None = None,
    is_deleted: bool = False,
) -> Event:
    event = Event(
        event_code=f"BOOK-{datetime.now(timezone.utc).timestamp()}-{seats}",
        name="Booking Test Concert",
        venue="Test Arena",
        category="Music",
        starts_at=starts_at or datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=price,
        available_seats=seats,
        is_deleted=is_deleted,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def book(client: TestClient, event_id: int, token: str, payload: object):
    return client.post(f"/api/events/{event_id}/book", json=payload, headers=auth(token))


def assert_inventory_unchanged(
    db_session: Session, event_id: int, original_seats: int
) -> None:
    db_session.expire_all()
    assert db_session.get(Event, event_id).available_seats == original_seats
    assert db_session.query(Booking).count() == 0


def test_user_can_book_one_ticket_and_get_confirmation(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=5)

    response = book(booking_client, event.id, user_token, {"tickets": 1})

    assert response.status_code == 201
    confirmation = response.json()
    assert confirmation["id"] > 0
    assert confirmation["user_id"] == int(decode_access_token(user_token)["sub"])
    assert confirmation["event_id"] == event.id
    assert confirmation["ticket_quantity"] == 1
    assert confirmation["total_price"] == "12.35"
    assert confirmation["status"] == "confirmed"
    assert confirmation["event"]["name"] == "Booking Test Concert"
    assert datetime.fromisoformat(confirmation["created_at"]).tzinfo is not None
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 4
    assert db_session.query(Booking).count() == 1


def test_multiple_tickets_deduct_inventory_and_calculate_exact_total(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=8, price=Decimal("19.95"))

    response = book(booking_client, event.id, user_token, {"tickets": 3})

    assert response.status_code == 201
    assert response.json()["total_price"] == "59.85"
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 5


def test_booking_records_authenticated_user_and_confirmed_status(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session)

    response = book(booking_client, event.id, user_token, {"tickets": 2})
    db_session.expire_all()
    booking = db_session.query(Booking).one()

    assert response.status_code == 201
    assert booking.user_id == response.json()["user_id"]
    assert booking.event_id == event.id
    assert booking.ticket_quantity == 2
    assert booking.total_price == Decimal("24.70")
    assert booking.status is BookingStatus.CONFIRMED


def test_booking_exactly_all_remaining_tickets_is_allowed(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=2)

    response = book(booking_client, event.id, user_token, {"tickets": 2})

    assert response.status_code == 201
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 0


@pytest.mark.parametrize(
    ("seats", "tickets", "expected_status"),
    [(0, 1, 409), (2, 3, 409)],
)
def test_sold_out_and_over_capacity_bookings_do_not_mutate_data(
    booking_client: TestClient,
    db_session: Session,
    user_token: str,
    seats: int,
    tickets: int,
    expected_status: int,
) -> None:
    event = add_event(db_session, seats=seats)

    response = book(booking_client, event.id, user_token, {"tickets": tickets})

    assert response.status_code == expected_status
    assert_inventory_unchanged(db_session, event.id, seats)


@pytest.mark.parametrize("tickets", [0, -1, 1.5, True, "not-a-number"])
def test_invalid_ticket_quantities_are_rejected_without_mutation(
    booking_client: TestClient, db_session: Session, user_token: str, tickets: object
) -> None:
    event = add_event(db_session, seats=6)

    response = book(booking_client, event.id, user_token, {"tickets": tickets})

    assert response.status_code == 422
    assert_inventory_unchanged(db_session, event.id, 6)


def test_missing_ticket_quantity_is_rejected(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=6)

    response = book(booking_client, event.id, user_token, {})

    assert response.status_code == 422
    assert_inventory_unchanged(db_session, event.id, 6)


def test_nonexistent_event_returns_not_found(booking_client: TestClient, user_token: str) -> None:
    response = book(booking_client, 999999, user_token, {"tickets": 1})

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_deleted_event_cannot_be_booked(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=6, is_deleted=True)

    response = book(booking_client, event.id, user_token, {"tickets": 1})

    assert response.status_code == 404
    assert_inventory_unchanged(db_session, event.id, 6)


@pytest.mark.parametrize("offset", [timedelta(days=-1), timedelta(minutes=-1)])
def test_past_or_already_started_event_cannot_be_booked(
    booking_client: TestClient,
    db_session: Session,
    user_token: str,
    offset: timedelta,
) -> None:
    event = add_event(db_session, seats=6, starts_at=datetime.now(timezone.utc) + offset)

    response = book(booking_client, event.id, user_token, {"tickets": 1})

    assert response.status_code == 409
    assert "started" in response.json()["detail"]
    assert_inventory_unchanged(db_session, event.id, 6)


def test_booking_requires_authentication_and_valid_jwt(
    booking_client: TestClient, db_session: Session
) -> None:
    event = add_event(db_session, seats=6)

    missing = booking_client.post(f"/api/events/{event.id}/book", json={"tickets": 1})
    invalid = booking_client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1},
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert missing.status_code == 401
    assert invalid.status_code == 401
    assert_inventory_unchanged(db_session, event.id, 6)


def test_booking_total_is_a_price_snapshot(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=6, price=Decimal("12.35"))
    admin_token = create_user_token(
        db_session, email="booking-admin@example.com", role=UserRole.ADMIN
    )

    booking_response = book(booking_client, event.id, user_token, {"tickets": 2})
    update_response = booking_client.put(
        f"/api/events/{event.id}",
        json={"ticket_price": "99.99"},
        headers=auth(admin_token),
    )
    db_session.expire_all()

    assert booking_response.status_code == 201
    assert update_response.status_code == 200
    assert db_session.query(Booking).one().total_price == Decimal("24.70")


def test_database_failure_rolls_back_seat_update_and_booking(
    booking_client: TestClient,
    db_session: Session,
    user_token: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = add_event(db_session, seats=6)

    def fail_commit(_session: Session) -> None:
        raise SQLAlchemyError("simulated internal database failure")

    monkeypatch.setattr(Session, "commit", fail_commit)
    response = book(booking_client, event.id, user_token, {"tickets": 2})
    monkeypatch.undo()

    assert response.status_code == 500
    assert response.json()["detail"] == "Booking could not be completed; no changes were saved"
    assert_inventory_unchanged(db_session, event.id, 6)


def test_concurrent_bookings_cannot_oversell_inventory(
    booking_client: TestClient, db_session: Session, user_token: str
) -> None:
    event = add_event(db_session, seats=5)
    barrier = Barrier(2)

    def request_booking(_: int):
        barrier.wait(timeout=5)
        return book(booking_client, event.id, user_token, {"tickets": 3})

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(request_booking, range(2)))

    assert sorted(response.status_code for response in responses) == [201, 409]
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 2
    assert db_session.query(Booking).count() == 1

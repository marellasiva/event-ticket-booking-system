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
def event_client(test_engine) -> Iterator[TestClient]:
    session_factory = build_session_factory(test_engine)
    app = create_app(initialize_schema=False)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def create_user_token(db_session: Session, role: UserRole = UserRole.USER) -> str:
    user = User(
        full_name=f"{role.value.title()} Event Tester",
        email=f"{role.value.lower()}-events@example.com",
        password_hash="test-only-not-used-for-login",
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    return create_access_token(user.id)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def event_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_code": "EVT-2031-001",
        "name": "Evening Jazz",
        "venue": "Riverside Hall",
        "category": "Music",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "24.50",
        "available_seats": 120,
    }
    payload.update(overrides)
    return payload


def create_event(client: TestClient, token: str, **overrides: object):
    return client.post("/api/events", json=event_payload(**overrides), headers=auth(token))


def test_admin_can_create_event_and_receive_generated_id(
    event_client: TestClient, db_session: Session
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = create_event(event_client, token)

    assert response.status_code == 201
    event = response.json()
    assert isinstance(event["id"], int)
    assert event["event_code"] == "EVT-2031-001"
    assert event["ticket_price"] == "24.50"
    assert event["available_seats"] == 120


def test_regular_user_cannot_create_event(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session)

    response = create_event(event_client, token)

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(event_client: TestClient) -> None:
    response = event_client.post("/api/events", json=event_payload())

    assert response.status_code == 401


def test_duplicate_event_code_is_rejected(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)
    assert create_event(event_client, token).status_code == 201

    response = create_event(event_client, token, name="Another Event")

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Evening Jazz"},
        {"event_code": "EVT-2031-001", "name": "Evening Jazz"},
    ],
)
def test_event_creation_requires_all_fields(
    event_client: TestClient, db_session: Session, payload: dict[str, object]
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = event_client.post("/api/events", json=payload, headers=auth(token))

    assert response.status_code == 422


@pytest.mark.parametrize("price", ["-0.01", "not-a-price", "25.999"])
def test_event_creation_rejects_invalid_ticket_price(
    event_client: TestClient, db_session: Session, price: str
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = create_event(event_client, token, ticket_price=price)

    assert response.status_code == 422


@pytest.mark.parametrize("seats", [-1, 1.5, "not-a-number"])
def test_event_creation_rejects_invalid_seat_count(
    event_client: TestClient, db_session: Session, seats: object
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = create_event(event_client, token, available_seats=seats)

    assert response.status_code == 422


def test_authenticated_user_lists_upcoming_events_in_start_time_order(
    event_client: TestClient, db_session: Session
) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session, UserRole.USER)
    later = datetime.now(timezone.utc) + timedelta(days=60)
    sooner = datetime.now(timezone.utc) + timedelta(days=10)
    create_event(event_client, admin_token, event_code="EVT-LATER", starts_at=later.isoformat())
    create_event(event_client, admin_token, event_code="EVT-SOONER", starts_at=sooner.isoformat())

    response = event_client.get("/api/events", headers=auth(user_token))

    assert response.status_code == 200
    assert [item["event_code"] for item in response.json()] == ["EVT-SOONER", "EVT-LATER"]
    assert all("available_seats" in item and "ticket_price" in item for item in response.json())


def test_upcoming_list_includes_sold_out_events(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session, UserRole.USER)
    create_event(event_client, admin_token, available_seats=0)

    response = event_client.get("/api/events", headers=auth(user_token))

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["available_seats"] == 0


def test_upcoming_list_excludes_started_events(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session, UserRole.USER)
    create_event(
        event_client,
        admin_token,
        starts_at=(datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(),
    )

    response = event_client.get("/api/events", headers=auth(user_token))

    assert response.status_code == 200
    assert response.json() == []


def test_upcoming_list_returns_empty_list_when_no_events_exist(
    event_client: TestClient, db_session: Session
) -> None:
    token = create_user_token(db_session)

    response = event_client.get("/api/events", headers=auth(token))

    assert response.status_code == 200
    assert response.json() == []


def test_event_list_requires_authentication(event_client: TestClient) -> None:
    response = event_client.get("/api/events")

    assert response.status_code == 401


def test_admin_can_update_event_details(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, token).json()

    response = event_client.put(
        f"/api/events/{created['id']}",
        json={"name": "Evening Jazz Gala", "ticket_price": "29.95"},
        headers=auth(token),
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Evening Jazz Gala"
    assert response.json()["ticket_price"] == "29.95"
    assert response.json()["event_code"] == "EVT-2031-001"


def test_regular_user_cannot_update_event(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session)
    created = create_event(event_client, admin_token).json()

    response = event_client.put(
        f"/api/events/{created['id']}", json={"name": "Changed"}, headers=auth(user_token)
    )

    assert response.status_code == 403


def test_event_update_rejects_another_events_code_but_keeps_own_code(
    event_client: TestClient, db_session: Session
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)
    first = create_event(event_client, token).json()
    second = create_event(event_client, token, event_code="EVT-2031-002").json()

    same_code = event_client.put(
        f"/api/events/{first['id']}",
        json={"event_code": first["event_code"], "name": "Updated"},
        headers=auth(token),
    )
    duplicate_code = event_client.put(
        f"/api/events/{first['id']}",
        json={"event_code": second["event_code"]},
        headers=auth(token),
    )

    assert same_code.status_code == 200
    assert same_code.json()["event_code"] == first["event_code"]
    assert duplicate_code.status_code == 409


def test_event_price_update_does_not_change_existing_booking_total(
    event_client: TestClient, db_session: Session
) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, admin_token).json()
    customer = User(
        full_name="Ticket Buyer",
        email="ticket-buyer@example.com",
        password_hash="test-only-not-used-for-login",
    )
    db_session.add(customer)
    db_session.commit()
    booking = Booking(
        user_id=customer.id,
        event_id=created["id"],
        ticket_quantity=2,
        total_price=Decimal("49.00"),
    )
    db_session.add(booking)
    db_session.commit()

    response = event_client.put(
        f"/api/events/{created['id']}",
        json={"ticket_price": "55.00"},
        headers=auth(admin_token),
    )
    db_session.expire_all()

    assert response.status_code == 200
    assert response.json()["ticket_price"] == "55.00"
    assert db_session.get(Booking, booking.id).total_price == Decimal("49.00")


def test_update_nonexistent_event_returns_404(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = event_client.put("/api/events/999999", json={"name": "Missing"}, headers=auth(token))

    assert response.status_code == 404


@pytest.mark.parametrize(
    "changes",
    [
        {"name": " "},
        {"ticket_price": "-1.00"},
        {"available_seats": -3},
        {"starts_at": "2031-07-18T19:30:00"},
        {"category": None},
    ],
)
def test_invalid_event_updates_are_rejected_without_mutation(
    event_client: TestClient, db_session: Session, changes: dict[str, object]
) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, token).json()

    response = event_client.put(
        f"/api/events/{created['id']}", json=changes, headers=auth(token)
    )
    db_session.expire_all()
    persisted = db_session.get(Event, created["id"])

    assert response.status_code == 422
    assert persisted.name == "Evening Jazz"
    assert persisted.ticket_price == Decimal("24.50")
    assert persisted.available_seats == 120


def test_delete_event_soft_deletes_without_losing_booking_history(
    event_client: TestClient, db_session: Session
) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    event_user = User(
        full_name="Booking Owner",
        email="booking-owner@example.com",
        password_hash="test-only-not-used-for-login",
    )
    db_session.add(event_user)
    db_session.commit()
    created = create_event(event_client, admin_token).json()
    booking = Booking(
        user_id=event_user.id,
        event_id=created["id"],
        ticket_quantity=2,
        total_price=Decimal("49.00"),
        status=BookingStatus.CONFIRMED,
    )
    db_session.add(booking)
    db_session.commit()

    response = event_client.delete(f"/api/events/{created['id']}", headers=auth(admin_token))
    event_client.get("/api/events", headers=auth(admin_token))
    db_session.expire_all()

    assert response.status_code == 204
    assert db_session.get(Booking, booking.id) is not None
    retained_event = db_session.get(Event, created["id"])
    assert retained_event is not None and retained_event.is_deleted is True
    assert all(item["id"] != created["id"] for item in event_client.get(
        "/api/events", headers=auth(admin_token)
    ).json())


def test_regular_user_cannot_delete_event(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session)
    created = create_event(event_client, admin_token).json()

    response = event_client.delete(f"/api/events/{created['id']}", headers=auth(user_token))

    assert response.status_code == 403


def test_delete_nonexistent_event_returns_404(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = event_client.delete("/api/events/999999", headers=auth(token))

    assert response.status_code == 404


def test_admin_can_add_available_seats_and_get_correct_total(
    event_client: TestClient, db_session: Session
) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, admin_token, available_seats=12).json()

    response = event_client.post(
        f"/api/events/{created['id']}/add-seats",
        json={"seats": 50},
        headers=auth(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 62
    assert db_session.get(Event, created["id"]).available_seats == 62


def test_regular_user_cannot_add_seats(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    user_token = create_user_token(db_session)
    created = create_event(event_client, admin_token, available_seats=12).json()

    response = event_client.post(
        f"/api/events/{created['id']}/add-seats", json={"seats": 5}, headers=auth(user_token)
    )

    assert response.status_code == 403
    assert db_session.get(Event, created["id"]).available_seats == 12


def test_unauthenticated_user_cannot_add_seats(event_client: TestClient, db_session: Session) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, admin_token).json()

    response = event_client.post(f"/api/events/{created['id']}/add-seats", json={"seats": 5})

    assert response.status_code == 401


@pytest.mark.parametrize("seats", [0, -5, 1.5, "not-an-integer"])
def test_invalid_seat_addition_is_rejected_without_changing_inventory(
    event_client: TestClient, db_session: Session, seats: object
) -> None:
    admin_token = create_user_token(db_session, UserRole.ADMIN)
    created = create_event(event_client, admin_token, available_seats=12).json()

    response = event_client.post(
        f"/api/events/{created['id']}/add-seats",
        json={"seats": seats},
        headers=auth(admin_token),
    )
    db_session.expire_all()

    assert response.status_code == 422
    assert db_session.get(Event, created["id"]).available_seats == 12


def test_add_seats_rejects_nonexistent_event(event_client: TestClient, db_session: Session) -> None:
    token = create_user_token(db_session, UserRole.ADMIN)

    response = event_client.post(
        "/api/events/999999/add-seats", json={"seats": 5}, headers=auth(token)
    )

    assert response.status_code == 404

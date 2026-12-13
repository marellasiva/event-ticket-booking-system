from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.database import build_session_factory, get_db
from app.main import create_app
from app.models import Event, User, UserRole


@pytest.fixture
def search_client(test_engine) -> Iterator[TestClient]:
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
        full_name="Search Tester",
        email="search-tester@example.com",
        password_hash="test-only-not-used-for-login",
        role=UserRole.USER,
    )
    db_session.add(user)
    db_session.commit()
    return create_access_token(user.id)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def add_event(
    db_session: Session,
    *,
    code: str,
    name: str = "Night Jazz Concert",
    venue: str = "Harbor Hall",
    category: str = "Concert",
    starts_at: datetime = datetime(2035, 6, 15, 20, 0, tzinfo=timezone.utc),
    price: Decimal = Decimal("125.00"),
    seats: int = 20,
    is_deleted: bool = False,
) -> Event:
    event = Event(
        event_code=code,
        name=name,
        venue=venue,
        category=category,
        starts_at=starts_at,
        ticket_price=price,
        available_seats=seats,
        is_deleted=is_deleted,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def codes(response) -> list[str]:
    return [event["event_code"] for event in response.json()]


def test_search_matches_full_event_name(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-NAME")

    response = search_client.get(
        "/api/events/search", params={"name": "Night Jazz Concert"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-NAME"]


def test_search_supports_partial_name_matching(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-PARTIAL", name="Summer Jazz Festival")

    response = search_client.get(
        "/api/events/search", params={"name": "Jazz Fest"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-PARTIAL"]


def test_search_treats_like_wildcards_as_literal_search_text(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-PERCENT", name="100% Live Music")
    add_event(db_session, code="SEARCH-OTHER", name="100 Live Music")

    response = search_client.get(
        "/api/events/search", params={"name": "%"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-PERCENT"]


def test_name_search_is_case_insensitive(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-CASE", name="Broadway Musical")

    response = search_client.get(
        "/api/events/search", params={"name": "bRoAdWaY"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-CASE"]


def test_search_supports_partial_case_insensitive_venue_matching(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-VENUE", venue="Grand Riverside Theater")

    response = search_client.get(
        "/api/events/search", params={"venue": "RIVERSIDE"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-VENUE"]


def test_search_filters_by_case_insensitive_category(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SEARCH-CATEGORY", category="Theatre")
    add_event(db_session, code="OTHER-CATEGORY", category="Concert")

    response = search_client.get(
        "/api/events/search", params={"category": "THEATRE"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == ["SEARCH-CATEGORY"]


def test_search_filters_by_inclusive_date_range(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(
        db_session,
        code="DATE-START",
        starts_at=datetime(2035, 6, 15, 0, 0, tzinfo=timezone.utc),
    )
    add_event(
        db_session,
        code="DATE-END",
        starts_at=datetime(2035, 6, 17, 23, 59, tzinfo=timezone.utc),
    )
    add_event(
        db_session,
        code="DATE-AFTER",
        starts_at=datetime(2035, 6, 18, 0, 0, tzinfo=timezone.utc),
    )

    response = search_client.get(
        "/api/events/search",
        params={"start_date": "2035-06-15", "end_date": "2035-06-17"},
        headers=auth(user_token),
    )

    assert response.status_code == 200
    assert codes(response) == ["DATE-START", "DATE-END"]


def test_search_filters_by_inclusive_price_range(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="PRICE-LOW", price=Decimal("99.99"))
    add_event(db_session, code="PRICE-MIN", price=Decimal("100.00"))
    add_event(db_session, code="PRICE-MID", price=Decimal("250.00"))
    add_event(db_session, code="PRICE-MAX", price=Decimal("1000.00"))
    add_event(db_session, code="PRICE-HIGH", price=Decimal("1000.01"))

    response = search_client.get(
        "/api/events/search",
        params={"min_price": "100", "max_price": "1000"},
        headers=auth(user_token),
    )

    assert response.status_code == 200
    assert codes(response) == ["PRICE-MIN", "PRICE-MID", "PRICE-MAX"]


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"start_date": "2035-06-16"}, ["DATE-16", "DATE-17"]),
        ({"end_date": "2035-06-16"}, ["DATE-15", "DATE-16"]),
    ],
)
def test_search_supports_each_date_boundary_individually(
    search_client: TestClient,
    db_session: Session,
    user_token: str,
    filters: dict[str, str],
    expected: list[str],
) -> None:
    for day in (15, 16, 17):
        add_event(
            db_session,
            code=f"DATE-{day}",
            starts_at=datetime(2035, 6, day, 12, 0, tzinfo=timezone.utc),
        )

    response = search_client.get(
        "/api/events/search", params=filters, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == expected


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"min_price": "200"}, ["BOUNDARY-200", "BOUNDARY-250"]),
        ({"max_price": "200"}, ["BOUNDARY-100", "BOUNDARY-200"]),
    ],
)
def test_search_supports_each_price_boundary_individually(
    search_client: TestClient,
    db_session: Session,
    user_token: str,
    filters: dict[str, str],
    expected: list[str],
) -> None:
    for code, price in (
        ("BOUNDARY-100", "100.00"),
        ("BOUNDARY-200", "200.00"),
        ("BOUNDARY-250", "250.00"),
    ):
        add_event(db_session, code=code, price=Decimal(price))

    response = search_client.get(
        "/api/events/search", params=filters, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert codes(response) == expected


def test_empty_search_parameters_are_treated_as_unset(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="EMPTY-FIRST", name="First Show")
    add_event(db_session, code="EMPTY-SECOND", name="Second Show")

    response = search_client.get(
        "/api/events/search",
        params={
            "name": " ",
            "venue": "",
            "category": " ",
            "start_date": "",
            "end_date": "",
            "min_price": "",
            "max_price": "",
        },
        headers=auth(user_token),
    )

    assert response.status_code == 200
    assert codes(response) == ["EMPTY-FIRST", "EMPTY-SECOND"]


def test_search_combines_all_supplied_filters(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(
        db_session,
        code="COMBINED-MATCH",
        name="Summer Jazz Concert",
        venue="East Harbor Hall",
        category="Concert",
        starts_at=datetime(2035, 6, 16, 20, 0, tzinfo=timezone.utc),
        price=Decimal("200.00"),
    )
    add_event(db_session, code="COMBINED-WRONG-CATEGORY", category="Festival")
    add_event(db_session, code="COMBINED-WRONG-VENUE", venue="West Stadium")
    add_event(db_session, code="COMBINED-WRONG-PRICE", price=Decimal("500.00"))

    response = search_client.get(
        "/api/events/search",
        params={
            "name": "jazz",
            "venue": "harbor",
            "category": "concert",
            "start_date": "2035-06-15",
            "end_date": "2035-06-17",
            "min_price": "150",
            "max_price": "250",
        },
        headers=auth(user_token),
    )

    assert response.status_code == 200
    assert codes(response) == ["COMBINED-MATCH"]
    result = response.json()[0]
    assert result["available_seats"] == 20
    assert result["ticket_price"] == "200.00"


def test_search_without_filters_returns_all_upcoming_events(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="ALL-FIRST", starts_at=datetime(2035, 6, 15, tzinfo=timezone.utc))
    add_event(db_session, code="ALL-SECOND", starts_at=datetime(2035, 6, 16, tzinfo=timezone.utc))

    response = search_client.get("/api/events/search", headers=auth(user_token))

    assert response.status_code == 200
    assert codes(response) == ["ALL-FIRST", "ALL-SECOND"]


def test_search_returns_empty_list_when_nothing_matches(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="NO-MATCH")

    response = search_client.get(
        "/api/events/search", params={"name": "No Such Performance"}, headers=auth(user_token)
    )

    assert response.status_code == 200
    assert response.json() == []


def test_search_excludes_past_events(search_client: TestClient, db_session: Session, user_token: str) -> None:
    add_event(
        db_session,
        code="PAST-EVENT",
        starts_at=datetime(2020, 6, 15, tzinfo=timezone.utc),
    )

    response = search_client.get("/api/events/search", headers=auth(user_token))

    assert response.status_code == 200
    assert response.json() == []


def test_search_excludes_soft_deleted_events(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="DELETED-EVENT", is_deleted=True)
    add_event(db_session, code="VISIBLE-EVENT")

    response = search_client.get("/api/events/search", headers=auth(user_token))

    assert response.status_code == 200
    assert codes(response) == ["VISIBLE-EVENT"]


def test_search_includes_sold_out_upcoming_events(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="SOLD-OUT", seats=0)

    response = search_client.get("/api/events/search", headers=auth(user_token))

    assert response.status_code == 200
    assert response.json()[0]["available_seats"] == 0


def test_search_rejects_invalid_date_format(
    search_client: TestClient, user_token: str
) -> None:
    response = search_client.get(
        "/api/events/search", params={"start_date": "not-a-date"}, headers=auth(user_token)
    )

    assert response.status_code == 422


def test_search_rejects_start_date_after_end_date(
    search_client: TestClient, user_token: str
) -> None:
    response = search_client.get(
        "/api/events/search",
        params={"start_date": "2035-06-18", "end_date": "2035-06-15"},
        headers=auth(user_token),
    )

    assert response.status_code == 422
    assert "start_date" in response.json()["detail"]


def test_search_rejects_minimum_price_above_maximum(
    search_client: TestClient, user_token: str
) -> None:
    response = search_client.get(
        "/api/events/search",
        params={"min_price": "100.00", "max_price": "99.99"},
        headers=auth(user_token),
    )

    assert response.status_code == 422
    assert "min_price" in response.json()["detail"]


@pytest.mark.parametrize("parameter", ["min_price", "max_price"])
def test_search_rejects_negative_price(
    search_client: TestClient, user_token: str, parameter: str
) -> None:
    response = search_client.get(
        "/api/events/search", params={parameter: "-0.01"}, headers=auth(user_token)
    )

    assert response.status_code == 422


def test_search_rejects_unauthenticated_request(search_client: TestClient) -> None:
    response = search_client.get("/api/events/search")

    assert response.status_code == 401


def test_search_rejects_invalid_jwt(search_client: TestClient) -> None:
    response = search_client.get(
        "/api/events/search", headers={"Authorization": "Bearer definitely-invalid"}
    )

    assert response.status_code == 401


def test_administrator_can_search_events(
    search_client: TestClient, db_session: Session
) -> None:
    administrator = User(
        full_name="Search Administrator",
        email="search-admin@example.com",
        password_hash="test-only-not-used-for-login",
        role=UserRole.ADMIN,
    )
    db_session.add(administrator)
    db_session.commit()
    admin_token = create_access_token(administrator.id)
    add_event(db_session, code="ADMIN-SEARCH")

    response = search_client.get("/api/events/search", headers=auth(admin_token))

    assert response.status_code == 200
    assert codes(response) == ["ADMIN-SEARCH"]


def test_search_results_are_sorted_by_start_time(
    search_client: TestClient, db_session: Session, user_token: str
) -> None:
    add_event(db_session, code="ORDER-LATE", starts_at=datetime(2035, 6, 16, tzinfo=timezone.utc))
    add_event(db_session, code="ORDER-EARLY", starts_at=datetime(2035, 6, 15, tzinfo=timezone.utc))

    response = search_client.get("/api/events/search", headers=auth(user_token))

    assert response.status_code == 200
    assert codes(response) == ["ORDER-EARLY", "ORDER-LATE"]

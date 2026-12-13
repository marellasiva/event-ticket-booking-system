from datetime import datetime, timezone

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.models import Event, User, UserRole
from app.services.seed import seed_development_data


def test_seed_script_is_repeatable_and_creates_secure_admin_only_when_provided(db_session) -> None:
    first = seed_development_data(
        db_session,
        admin_email="seed-admin@example.com",
        admin_password="SeedAdminPreviewPassphrase93",
    )
    second = seed_development_data(
        db_session,
        admin_email="seed-admin@example.com",
        admin_password="SeedAdminPreviewPassphrase93",
    )

    assert first["events_created"] + first["events_updated"] >= 12
    assert second["events_created"] == 0
    assert second["events_updated"] >= 12
    assert db_session.scalar(select(User).where(User.role == UserRole.ADMIN)).email == "seed-admin@example.com"


def test_seed_events_are_persistent_and_have_future_dates(db_session) -> None:
    seed_development_data(db_session)

    events = db_session.scalars(select(Event)).all()
    now = datetime.now(timezone.utc)

    assert len(events) >= 12
    assert all(event.starts_at > now for event in events)
    assert all(event.ticket_price >= 0 for event in events)
    assert all(event.available_seats > 0 for event in events)


def test_seed_contains_at_least_twelve_realistic_future_events(db_session) -> None:
    seed_development_data(db_session)

    events = db_session.scalars(select(Event)).all()
    now = datetime.now(timezone.utc)

    assert len(events) >= 12
    assert len({event.event_code for event in events}) == len(events)
    assert all(event.starts_at > now for event in events)
    assert all(event.available_seats > 0 for event in events)

    categories = {event.category for event in events}
    assert {"Music", "Technology", "Cricket", "Cultural", "Theatre", "Workshop"}.issubset(categories)


def test_seed_rejects_invalid_admin_email(db_session) -> None:
    with pytest.raises(ValidationError):
        seed_development_data(
            db_session,
            admin_email="invalid@admin.local",
            admin_password="SeedAdminPreviewPassphrase93",
        )

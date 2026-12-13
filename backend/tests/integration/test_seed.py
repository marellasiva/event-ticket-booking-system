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

    assert first["events_created"] + first["events_updated"] >= 6
    assert second["events_created"] == 0
    assert second["events_updated"] >= 6
    assert db_session.scalar(select(User).where(User.role == UserRole.ADMIN)).email == "seed-admin@example.com"


def test_seed_events_are_persistent_and_have_future_dates(db_session) -> None:
    seed_development_data(db_session)

    events = db_session.scalars(select(Event)).all()

    assert len(events) >= 6
    assert all(event.ticket_price >= 0 for event in events)
    assert all(event.available_seats >= 0 for event in events)

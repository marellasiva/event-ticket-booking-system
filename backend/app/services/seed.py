"""Repeatable, database-backed development seed service."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas.auth import RegistrationRequest
from app.services.users import (
    AdminAlreadyExistsError,
    DuplicateEmailError,
    create_initial_admin,
)


SAMPLE_EVENTS = (
    ("EVT-MUSIC-2035", "Midnight Jazz Sessions", "The Glasshouse", "Music", 38, Decimal("1250.00")),
    ("EVT-ROCK-2035", "Indie Rock Under the Stars", "Skyline Amphitheatre", "Music", 90, Decimal("1750.00")),
    ("EVT-TECH-2035", "Future Technology Conference", "Innovation Arena", "Technology", 180, Decimal("2499.00")),
    ("EVT-AI-2035", "Artificial Intelligence Summit", "Digital District Hub", "Technology", 120, Decimal("2999.00")),
    ("EVT-CRICKET-2035", "City Cricket Premier Night", "Riverside Cricket Stadium", "Cricket", 300, Decimal("799.00")),
    ("EVT-T20-2035", "Champions T20 Showdown", "Metropolitan Sports Ground", "Cricket", 420, Decimal("1299.00")),
    ("EVT-CULTURE-2035", "Crafts and Culture Fair", "Central Gardens", "Cultural", 220, Decimal("499.00")),
    ("EVT-FESTIVAL-2035", "Festival of Colours", "Union Cultural Grounds", "Cultural", 350, Decimal("699.00")),
    ("EVT-THEATRE-2035", "Modern Theatre Evening", "Civic Arts Center", "Theatre", 90, Decimal("899.00")),
    ("EVT-COMEDY-2035", "City Stage Comedy Showcase", "Royal Theatre Hall", "Theatre", 110, Decimal("649.00")),
    ("EVT-WORKSHOP-2035", "Design Systems Workshop", "Studio 4", "Workshop", 45, Decimal("1499.00")),
    ("EVT-PHOTOGRAPHY-2035", "Street Photography Walkshop", "Old Town Learning Studio", "Workshop", 32, Decimal("999.00")),
)


def seed_development_data(
    db: Session,
    *,
    admin_email: str | None = None,
    admin_password: str | None = None,
) -> dict[str, int]:
    """Create a validated development admin and upsert sample events."""

    if admin_email and admin_password:
        admin_data = RegistrationRequest(
            full_name="EventHub Development Administrator",
            email=admin_email,
            password=admin_password,
        )

        try:
            create_initial_admin(
                db,
                full_name=admin_data.full_name,
                email=admin_data.email,
                password=admin_data.password,
            )
        except (AdminAlreadyExistsError, DuplicateEmailError):
            pass

    created = 0
    updated = 0
    now = datetime.now(timezone.utc)

    for index, (code, name, venue, category, seats, price) in enumerate(SAMPLE_EVENTS):

        event = db.scalar(
            select(Event).where(Event.event_code == code)
        )

        starts_at = now + timedelta(days=14 + index * 7)

        if event is None:
            db.add(
                Event(
                    event_code=code,
                    name=name,
                    venue=venue,
                    category=category,
                    starts_at=starts_at,
                    ticket_price=price,
                    available_seats=seats,
                )
            )
            created += 1

        else:
            event.name = name
            event.venue = venue
            event.category = category
            event.ticket_price = price

            # Preserve existing seat inventory and deletion status.
            updated += 1

    db.commit()

    return {
        "events_created": created,
        "events_updated": updated,
    }
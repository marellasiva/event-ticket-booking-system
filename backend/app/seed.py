"""Repeatable development seed entrypoint."""

from __future__ import annotations

import argparse
import getpass
import os

from app.database import SessionLocal, initialize_database
from app.services.seed import seed_development_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed development events and an optional initial administrator.")
    parser.add_argument("--admin-email", default=os.getenv("SEED_ADMIN_EMAIL") or os.getenv("EVENTHUB_ADMIN_EMAIL"))
    parser.add_argument("--admin-password", default=os.getenv("SEED_ADMIN_PASSWORD") or os.getenv("EVENTHUB_ADMIN_PASSWORD"))
    args = parser.parse_args()

    admin_email = args.admin_email
    admin_password = args.admin_password
    if admin_email and not admin_password:
        admin_password = getpass.getpass("Development administrator password (hidden): ")
    if admin_password and not admin_email:
        admin_email = input("Development administrator email: ").strip()

    initialize_database()
    with SessionLocal() as db:
        result = seed_development_data(
            db,
            admin_email=admin_email,
            admin_password=admin_password,
        )

    print(
        "EventHub development seed complete: "
        f"{result['events_created']} created, {result['events_updated']} updated."
    )


if __name__ == "__main__":
    main()

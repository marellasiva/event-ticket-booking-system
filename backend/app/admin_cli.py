"""Interactive, one-time bootstrap for the first EventHub administrator."""

from __future__ import annotations

import getpass
import sys

from pydantic import ValidationError
from app.database import SessionLocal, initialize_database
from app.schemas.auth import RegistrationRequest
from app.services.users import (
    AdminAlreadyExistsError,
    DuplicateEmailError,
    create_initial_admin,
)


def main() -> None:
    """Prompt privately for credentials and create an initial admin only."""
    full_name = input("Administrator full name: ").strip()
    email = input("Administrator email: ").strip()
    password = getpass.getpass("Administrator password (hidden): ")
    confirmation = getpass.getpass("Confirm password (hidden): ")

    if password != confirmation:
        print("Passwords do not match.", file=sys.stderr)
        raise SystemExit(2)

    try:
        request = RegistrationRequest(full_name=full_name, email=email, password=password)
    except ValidationError:
        print(
            "Invalid details. Check the name, email format, and password requirements.",
            file=sys.stderr,
        )
        raise SystemExit(2) from None

    initialize_database()
    with SessionLocal() as db:
        try:
            create_initial_admin(
                db,
                full_name=request.full_name,
                email=str(request.email),
                password=request.password,
            )
        except AdminAlreadyExistsError:
            print("An administrator already exists; bootstrap was refused.", file=sys.stderr)
            raise SystemExit(1) from None
        except DuplicateEmailError:
            print("That email address is already registered.", file=sys.stderr)
            raise SystemExit(1) from None

    print("Initial administrator created successfully.")


if __name__ == "__main__":
    main()

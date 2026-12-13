"""User creation service shared by registration and admin provisioning."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import User, UserRole


class DuplicateEmailError(Exception):
    """Raised when a normalized email address is already registered."""


class AdminAlreadyExistsError(Exception):
    """Raised when an initial administrator is already present."""


def create_user(
    db: Session,
    *,
    full_name: str,
    email: str,
    password: str,
    role: UserRole = UserRole.USER,
) -> User:
    """Persist a new user, hashing the password and handling concurrent duplicates."""
    normalized_email = email.strip().lower()
    existing_user_id = db.scalar(select(User.id).where(User.email == normalized_email))
    if existing_user_id is not None:
        raise DuplicateEmailError(normalized_email)

    user = User(
        full_name=full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(password),
        role=role,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise DuplicateEmailError(normalized_email) from error
    db.refresh(user)
    return user


def create_initial_admin(
    db: Session,
    *,
    full_name: str,
    email: str,
    password: str,
) -> User:
    """Create the one-time bootstrap administrator, refusing repeat bootstrap."""
    admin_exists = db.scalar(select(User.id).where(User.role == UserRole.ADMIN).limit(1))
    if admin_exists is not None:
        raise AdminAlreadyExistsError
    return create_user(
        db,
        full_name=full_name,
        email=email,
        password=password,
        role=UserRole.ADMIN,
    )

from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models import UserRole
from app.services.users import AdminAlreadyExistsError, create_initial_admin


def test_initial_admin_is_created_with_admin_role_and_hashed_password(
    db_session: Session,
) -> None:
    administrator = create_initial_admin(
        db_session,
        full_name="First Admin",
        email="first-admin@example.com",
        password="SecureAdminPassphrase9",
    )

    assert administrator.role is UserRole.ADMIN
    assert administrator.password_hash != "SecureAdminPassphrase9"
    assert administrator.password_hash.startswith("$argon2id$")
    assert verify_password("SecureAdminPassphrase9", administrator.password_hash)


def test_bootstrap_refuses_to_create_a_second_administrator(db_session: Session) -> None:
    create_initial_admin(
        db_session,
        full_name="First Admin",
        email="first-admin@example.com",
        password="SecureAdminPassphrase9",
    )

    with pytest.raises(AdminAlreadyExistsError):
        create_initial_admin(
            db_session,
            full_name="Second Admin",
            email="second-admin@example.com",
            password="AnotherSecurePassphrase9",
        )

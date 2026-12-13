from __future__ import annotations

from datetime import timedelta
from typing import Iterator

import jwt
import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin_user, get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database import build_session_factory, get_db
from app.main import create_app
from app.models import User, UserRole


@pytest.fixture
def client(test_engine) -> Iterator[TestClient]:
    """Use an isolated SQLite engine for every API request in this test."""
    session_factory = build_session_factory(test_engine)
    app = create_app(initialize_schema=False)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    @app.get("/test/auth/me")
    def test_me(current_user: User = Depends(get_current_user)) -> dict[str, str | int]:
        return {"id": current_user.id, "email": current_user.email, "role": current_user.role.value}

    @app.get("/test/auth/admin")
    def test_admin(
        current_user: User = Depends(get_current_admin_user),
    ) -> dict[str, str | int]:
        return {"id": current_user.id, "role": current_user.role.value}

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def register(client: TestClient, **overrides: object):
    payload: dict[str, object] = {
        "full_name": "Sam Rivera",
        "email": "sam@example.com",
        "password": "CorrectHorseBattery9",
    }
    payload.update(overrides)
    return client.post("/api/auth/register", json=payload)


def test_registration_creates_user_and_never_returns_password_or_hash(client: TestClient) -> None:
    response = register(client)

    assert response.status_code == 201
    user = response.json()
    assert user["full_name"] == "Sam Rivera"
    assert user["email"] == "sam@example.com"
    assert user["role"] == "USER"
    assert "password" not in user
    assert "password_hash" not in user


def test_registration_hashes_password_with_argon2(client: TestClient, db_session: Session) -> None:
    response = register(client)
    user = db_session.query(User).filter_by(email="sam@example.com").one()

    assert response.status_code == 201
    assert user.password_hash.startswith("$argon2id$")
    assert user.password_hash != "CorrectHorseBattery9"
    assert verify_password("CorrectHorseBattery9", user.password_hash)
    assert not verify_password("incorrect", user.password_hash)


def test_duplicate_email_is_rejected_case_insensitively(client: TestClient) -> None:
    assert register(client).status_code == 201

    duplicate = register(client, email="SAM@EXAMPLE.COM")

    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "Email already registered"


def test_invalid_email_is_rejected(client: TestClient) -> None:
    response = register(client, email="not-an-email")

    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "sam@example.com", "password": "CorrectHorseBattery9"},
        {"full_name": "Sam Rivera", "password": "CorrectHorseBattery9"},
        {"full_name": "Sam Rivera", "email": "sam@example.com"},
    ],
)
def test_registration_requires_every_field(client: TestClient, payload: dict[str, str]) -> None:
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize("password", ["short", "", "        "])
def test_registration_rejects_invalid_password(client: TestClient, password: str) -> None:
    response = register(client, password=password)

    assert response.status_code == 422


def test_registration_cannot_escalate_to_admin(client: TestClient) -> None:
    response = register(client, role="ADMIN")

    assert response.status_code == 422
    assert response.json()["detail"]


def test_login_returns_bearer_token_for_valid_credentials(client: TestClient) -> None:
    assert register(client).status_code == 201

    response = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "CorrectHorseBattery9"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] > 0
    assert body["access_token"]


def test_login_rejects_incorrect_password(client: TestClient) -> None:
    assert register(client).status_code == 201

    response = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "WrongPassword999"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_rejects_unregistered_email(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "CorrectHorseBattery9"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_access_token_contains_user_and_expiry_claims(client: TestClient) -> None:
    user = register(client).json()
    token_response = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "CorrectHorseBattery9"},
    )
    claims = jwt.decode(
        token_response.json()["access_token"],
        "test-only-secret-key-with-at-least-32-characters",
        algorithms=["HS256"],
        issuer="eventhub",
    )

    assert claims["sub"] == str(user["id"])
    assert claims["exp"] > claims["iat"]
    assert claims["iss"] == "eventhub"


def test_valid_token_authenticates_current_user(client: TestClient) -> None:
    register(client)
    token = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "CorrectHorseBattery9"},
    ).json()["access_token"]

    response = client.get("/test/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "sam@example.com"
    assert response.json()["role"] == "USER"


@pytest.mark.parametrize("authorization", [None, "Bearer invalid-token"])
def test_missing_or_invalid_token_is_rejected(
    client: TestClient, authorization: str | None
) -> None:
    headers = {} if authorization is None else {"Authorization": authorization}
    response = client.get("/test/auth/me", headers=headers)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_expired_token_is_rejected(client: TestClient) -> None:
    user = register(client).json()
    token = create_access_token(user["id"], expires_delta=timedelta(seconds=-1))

    response = client.get("/test/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_regular_user_cannot_access_admin_dependency(
    client: TestClient, db_session: Session
) -> None:
    register(client)
    token = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "CorrectHorseBattery9"},
    ).json()["access_token"]

    response = client.get("/test/auth/admin", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 403
    assert response.json()["detail"] == "Insufficient permissions"


def test_admin_can_access_admin_dependency(client: TestClient, db_session: Session) -> None:
    administrator = User(
        full_name="Event Administrator",
        email="admin@example.com",
        password_hash=hash_password("AdminPassphrase2026"),
        role=UserRole.ADMIN,
    )
    db_session.add(administrator)
    db_session.commit()

    token_response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "AdminPassphrase2026"},
    )
    response = client.get(
        "/test/auth/admin",
        headers={"Authorization": f"Bearer {token_response.json()['access_token']}"},
    )

    assert token_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["role"] == "ADMIN"


def test_create_access_token_uses_configured_lifetime() -> None:
    token = create_access_token(42)
    claims = jwt.decode(
        token,
        "test-only-secret-key-with-at-least-32-characters",
        algorithms=["HS256"],
        issuer="eventhub",
    )

    assert claims["sub"] == "42"
    assert claims["exp"] - claims["iat"] == 30 * 60


def test_authenticated_profile_returns_current_user_without_sensitive_fields(
    client: TestClient,
) -> None:
    assert register(client).status_code == 201
    token = client.post(
        "/api/auth/login",
        json={"email": "sam@example.com", "password": "CorrectHorseBattery9"},
    ).json()["access_token"]

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "sam@example.com"
    assert response.json()["role"] == "USER"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()

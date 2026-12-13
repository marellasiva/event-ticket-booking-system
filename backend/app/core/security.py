"""Password hashing and JWT access-token helpers."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


password_hasher = PasswordHash.recommended()
# A dummy Argon2 hash keeps unknown-email login attempts on a similar work path.
DUMMY_PASSWORD_HASH = password_hasher.hash("eventhub-dummy-password-verification")
TOKEN_ISSUER = "eventhub"


def hash_password(password: str) -> str:
    """Hash a plaintext password using the recommended Argon2id hasher."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a password against its Argon2id hash."""
    return password_hasher.verify(plain_password, password_hash)


def create_access_token(user_id: int, expires_delta: timedelta | None = None) -> str:
    """Create a signed token containing only identity and standard time claims."""
    issued_at = datetime.now(timezone.utc)
    lifetime = (
        timedelta(minutes=settings.access_token_expire_minutes)
        if expires_delta is None
        else expires_delta
    )
    expires_at = issued_at + lifetime
    claims = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": expires_at,
        "iss": TOKEN_ISSUER,
    }
    return jwt.encode(
        claims,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict[str, object]:
    """Verify signature, issuer, algorithm, and required access-token claims."""
    return jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        issuer=TOKEN_ISSUER,
        options={"require": ["sub", "iat", "exp", "iss"]},
    )

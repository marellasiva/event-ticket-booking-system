"""Public user registration and login endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.security import DUMMY_PASSWORD_HASH, create_access_token, verify_password
from app.database import get_db
from app.models import User
from app.schemas.auth import LoginRequest, RegistrationRequest, TokenResponse, UserResponse
from app.services.users import DuplicateEmailError, create_user


router = APIRouter(tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a standard user account",
)
def register_user(
    request: RegistrationRequest,
    db: Session = Depends(get_db),
) -> User:
    """Register a user; public requests cannot supply or elevate an account role."""
    try:
        return create_user(
            db,
            full_name=request.full_name,
            email=str(request.email),
            password=request.password,
        )
    except DuplicateEmailError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from None


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive a bearer access token",
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify credentials without revealing whether an email address exists."""
    user = db.scalar(select(User).where(User.email == str(request.email)))
    password_hash = user.password_hash if user is not None else DUMMY_PASSWORD_HASH
    password_matches = verify_password(request.password, password_hash)
    if user is None or not password_matches:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(user.id)
    return TokenResponse(
        access_token=token,
        expires_in=settings.access_token_expire_minutes * 60,
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the authenticated user's profile",
)
def get_my_profile(current_user: User = Depends(get_current_user)) -> User:
    """Return the caller's safe profile fields for role-aware frontend navigation."""
    return current_user

"""Environment-backed application settings with required secret validation."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Validated settings; secrets are never given an insecure code default."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = "sqlite:///./eventhub.db"
    jwt_secret_key: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0, le=1440)
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    @field_validator("database_url")
    @classmethod
    def require_persistent_sqlite(cls, value: str) -> str:
        try:
            database_url = make_url(value)
        except ArgumentError as error:
            raise ValueError("DATABASE_URL must be a valid SQLite URL") from error

        if database_url.get_backend_name() != "sqlite":
            raise ValueError("EventHub currently supports SQLite database URLs only")
        if database_url.database in (None, "", ":memory:"):
            raise ValueError("DATABASE_URL must point to a persistent SQLite file")
        return value

    @field_validator("jwt_secret_key")
    @classmethod
    def require_strong_secret(cls, value: SecretStr, info: ValidationInfo) -> SecretStr:
        secret = value.get_secret_value()
        if len(secret) < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 characters")
        if info.data.get("app_env") == "production" and "replace-with-" in secret.lower():
            raise ValueError("Replace the example JWT_SECRET_KEY before production use")
        return value


settings = Settings()

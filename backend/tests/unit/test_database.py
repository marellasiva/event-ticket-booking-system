from __future__ import annotations

from pathlib import Path

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.core.config import Settings, settings
from app.database import Base, build_session_factory, initialize_database


def test_application_database_defaults_to_persistent_sqlite() -> None:
    assert settings.database_url.startswith("sqlite:")
    assert ":memory:" not in settings.database_url


def test_test_session_uses_isolated_file_database(test_engine, test_database_path: Path) -> None:
    assert test_database_path.exists()
    assert test_engine.url.database == test_database_path.as_posix()
    assert test_engine.url.database != "./eventhub.db"


def test_session_factory_binds_sessions_to_requested_engine(test_engine) -> None:
    session_factory = build_session_factory(test_engine)

    with session_factory() as session:
        assert isinstance(session, Session)
        assert session.get_bind() is test_engine


def test_schema_initialization_creates_expected_tables(test_engine) -> None:
    initialize_database(test_engine)
    initialize_database(test_engine)
    table_names = set(inspect(test_engine).get_table_names())

    assert {"users", "events", "bookings"}.issubset(table_names)
    assert set(Base.metadata.tables).issuperset({"users", "events", "bookings"})


def test_sqlite_foreign_key_enforcement_is_enabled(test_engine) -> None:
    with test_engine.connect() as connection:
        enabled = connection.execute(text("PRAGMA foreign_keys")).scalar_one()

    assert enabled == 1


def test_jwt_secret_is_required_and_hidden_from_settings_repr() -> None:
    secret = "test-only-secret-key-with-at-least-32-characters"
    configured = Settings(
        _env_file=None,
        app_env="test",
        database_url="sqlite:///./isolated.db",
        jwt_secret_key=secret,
    )

    assert secret not in repr(configured)


def test_short_jwt_secret_is_rejected() -> None:
    try:
        Settings(
            _env_file=None,
            app_env="test",
            database_url="sqlite:///./isolated.db",
            jwt_secret_key="too-short",
        )
    except ValueError:
        return

    raise AssertionError("Settings accepted an insecurely short JWT secret")

"""Shared, isolated fixtures for backend tests."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

# Keep required runtime configuration deterministic before importing the app.
os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./eventhub.db"
os.environ["JWT_SECRET_KEY"] = "test-only-secret-key-with-at-least-32-characters"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"

from app.database import Base, build_engine, build_session_factory, initialize_database  # noqa: E402
from app import models  # noqa: E402,F401


@pytest.fixture
def test_database_path(tmp_path: Path) -> Path:
    """Return a unique file path that cannot be confused with the app database."""
    return tmp_path / "isolated-test.db"


@pytest.fixture
def test_engine(test_database_path: Path):
    """Create and dispose a fresh SQLite database for each test."""
    engine = build_engine(f"sqlite:///{test_database_path.as_posix()}")
    initialize_database(engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine) -> Iterator[Session]:
    """Provide a session bound only to the per-test SQLite file."""
    session_factory = build_session_factory(test_engine)
    with session_factory() as session:
        yield session

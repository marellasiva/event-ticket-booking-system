"""SQLAlchemy engine, declarative base, sessions, and schema initialization."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base shared by all persistent EventHub models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def _enable_sqlite_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
    """SQLite disables FK checks by default; enable them on every connection."""
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()


def build_engine(database_url: str) -> Engine:
    """Create an engine, enabling SQLite's thread and foreign-key safeguards."""
    parsed_url = make_url(database_url)
    connect_args = {"check_same_thread": False} if parsed_url.get_backend_name() == "sqlite" else {}
    engine = create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)
    if parsed_url.get_backend_name() == "sqlite":
        event.listen(engine, "connect", _enable_sqlite_foreign_keys)
    return engine


def build_session_factory(bind: Engine) -> sessionmaker[Session]:
    """Build sessions with explicit transaction boundaries and predictable reads."""
    return sessionmaker(bind=bind, autoflush=False, expire_on_commit=False, class_=Session)


engine = build_engine(settings.database_url)
SessionLocal = build_session_factory(engine)


def get_db() -> Iterator[Session]:
    """Yield one request-scoped session and always close it after use."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def initialize_database(target_engine: Engine | None = None) -> None:
    """Create any missing tables; safe to call again during application startup."""
    from app import models  # noqa: F401  Ensure model tables are registered first.

    Base.metadata.create_all(bind=engine if target_engine is None else target_engine)

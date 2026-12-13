"""FastAPI application factory and API router registration."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import initialize_database
from app.routers.auth import router as auth_router


def create_app(*, initialize_schema: bool = True) -> FastAPI:
    """Build the API; production startup initializes schema, tests can opt out."""

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        if initialize_schema:
            initialize_database()
        yield

    application = FastAPI(
        title="EventHub API",
        description="EventHub registration, authentication, and booking services.",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.include_router(auth_router, prefix="/api/auth")
    return application


app = create_app()

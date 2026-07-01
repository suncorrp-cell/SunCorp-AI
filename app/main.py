"""
SunCorp AI — FastAPI application entry point.

Wires routing, configuration, and database engine lifecycle.
Phase 1 exposes only the health check; no business APIs or auth.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.database.session import dispose_engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan: release database resources on shutdown.

    Engine is created lazily on first use; no tables are created in phase 1.
    """
    yield
    await dispose_engine()


def create_application() -> FastAPI:
    """Factory for the FastAPI application (testable, scalable wiring)."""
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="SunCorp AI — AI Operating System (Phase 1: Knowledge Base)",
        lifespan=lifespan,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
    )
    application.include_router(api_router)
    return application


app = create_application()

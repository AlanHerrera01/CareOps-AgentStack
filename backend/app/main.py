"""FastAPI application factory and entry point."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.infrastructure.persistence.sqlite import SqliteDatabase
from app.presentation.api.router import api_router
from app.presentation.middleware.error_handlers import register_exception_handlers
from app.presentation.middleware.request_id import RequestIdMiddleware

logger = logging.getLogger(__name__)

_OPENAPI_TAGS = [
    {
        "name": "Health",
        "description": "Process liveness. No external dependency is checked.",
    },
    {
        "name": "Services",
        "description": "Synthetic clinical service catalog. Read-only.",
    },
    {
        "name": "Incidents",
        "description": "Synthetic incidents and evidence timelines. Read-only.",
    },
]


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application."""
    app_settings = settings or get_settings()
    configure_logging(
        level=app_settings.log_level,
        service=app_settings.service_name,
        environment=app_settings.app_env,
    )

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        database = SqliteDatabase(app_settings.database_path)
        database.initialize()
        application.state.database = database
        application.state.catalog_repository = database.service_catalog_repository()
        application.state.incident_repository = database.incident_repository()
        logger.info(
            "service_started",
            extra={
                "service": app_settings.service_name,
                "version": app_settings.app_version,
                "environment": app_settings.app_env,
            },
        )
        try:
            yield
        finally:
            logger.info(
                "service_stopped",
                extra={"service": app_settings.service_name},
            )

    application = FastAPI(
        title=f"{app_settings.app_name} API",
        version=app_settings.app_version,
        description=(
            "Backend for CareOps AI. Synthetic healthcare IT resilience data only. "
            "No clinical diagnosis and no real patient data."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        openapi_tags=_OPENAPI_TAGS,
        lifespan=lifespan,
    )
    application.state.settings = app_settings

    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "OPTIONS"],
        allow_headers=["Accept", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
        max_age=600,
    )
    application.add_middleware(RequestIdMiddleware)

    register_exception_handlers(application)
    application.include_router(api_router, prefix=app_settings.api_v1_prefix)
    return application


app = create_app()

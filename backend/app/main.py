"""FastAPI application factory and entry point."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.infrastructure.database.engine import create_database_engine
from app.infrastructure.database.session import Database
from app.presentation.api.router import api_router
from app.presentation.middleware.error_handlers import register_exception_handlers

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application."""
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        database = Database(create_database_engine(app_settings))
        application.state.database = database
        logger.info(
            "service_started",
            extra={
                "service": app_settings.app_name,
                "version": app_settings.app_version,
                "environment": app_settings.environment,
            },
        )
        try:
            yield
        finally:
            database.close()
            logger.info("service_stopped", extra={"service": app_settings.app_name})

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        description="CareOps AI backend API. Synthetic data only.",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["Content-Type"],
    )

    register_exception_handlers(application)
    application.include_router(api_router, prefix=app_settings.api_v1_prefix)
    return application


app = create_app()

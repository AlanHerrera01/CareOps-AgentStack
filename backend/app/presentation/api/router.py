"""Versioned API router composition."""

from fastapi import APIRouter

from app.presentation.api.catalog import router as catalog_router
from app.presentation.api.health import router as health_router
from app.presentation.api.incidents import router as incidents_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(catalog_router)
api_router.include_router(incidents_router)

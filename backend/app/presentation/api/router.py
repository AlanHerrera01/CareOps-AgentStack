"""Versioned API router."""

from fastapi import APIRouter

from app.presentation.api import catalog, health, incidents

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(catalog.router)
api_router.include_router(incidents.router)

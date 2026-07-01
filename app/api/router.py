"""Root API router aggregating versioned sub-routers."""

from fastapi import APIRouter

from app.api.v1.health import router as health_router

api_router = APIRouter()

# Spec: GET /health (no version prefix)
api_router.include_router(health_router, tags=["health"])

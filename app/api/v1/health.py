"""Health check endpoint for load balancers and orchestration probes."""

from fastapi import APIRouter

from app.core.constants import APPLICATION_NAME
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Liveness probe — does not require database connectivity.

    Returns application identity and operational status.
    """
    return HealthResponse(status="ok", application=APPLICATION_NAME)

"""Health check response schema."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Standard health probe payload."""

    status: str = Field(..., examples=["ok"])
    application: str = Field(..., examples=["SunCorp AI"])

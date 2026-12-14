"""Health check response contract."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Public health status of the backend service."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "ok",
                "service": "CareOps AI",
                "version": "0.1.0",
                "environment": "development",
            }
        }
    )

    status: Literal["ok"] = Field(description="Service health indicator.")
    service: str = Field(description="Service name.")
    version: str = Field(description="Backend application version.")
    environment: str = Field(description="Active runtime environment.")

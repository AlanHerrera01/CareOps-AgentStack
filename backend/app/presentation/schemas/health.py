"""Health check response contract."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Public health status of the backend process.

    Only the process is reported. External services that are not connected
    (Gemini, Amazon Bedrock, AWS, DynamoDB or S3) are never reported as healthy.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "service": "careops-api",
                "version": "0.1.0",
            }
        }
    )

    status: Literal["healthy"] = Field(description="Process health indicator.")
    service: str = Field(description="Stable service identifier.")
    version: str = Field(description="Backend application version.")

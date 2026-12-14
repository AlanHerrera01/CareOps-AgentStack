"""Public response schemas for the synthetic service catalog."""

from pydantic import BaseModel

from app.domain.incidents.models import Criticality


class ServiceResponse(BaseModel):
    """One synthetic service in the catalog."""

    id: str
    name: str
    tier: int
    criticality: Criticality
    description: str
    depends_on: list[str]


class ServiceListResponse(BaseModel):
    """Complete service catalog."""

    items: list[ServiceResponse]
    total: int

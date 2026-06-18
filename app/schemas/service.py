from __future__ import annotations

from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    organization_id: str
    environment_id: str | None = None
    name: str = Field(min_length=2, max_length=120)
    code: str = Field(min_length=2, max_length=80)
    description: str | None = None
    health_endpoint: str | None = None


class ServiceUpdate(BaseModel):
    environment_id: str | None = None
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = None
    health_endpoint: str | None = None
    is_active: bool | None = None


class ServiceOwnershipAssign(BaseModel):
    team_id: str
    is_primary: bool = False


class ServiceHealthSummary(BaseModel):
    service_id: str
    latest_status: str
    checks_last_24h: int

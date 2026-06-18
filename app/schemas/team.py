from __future__ import annotations

from pydantic import BaseModel, Field


class TeamCreate(BaseModel):
    organization_id: str
    name: str = Field(min_length=2, max_length=120)
    description: str | None = None


class TeamUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = None


class TeamMemberAdd(BaseModel):
    user_id: str
    role: str = 'engineer'


class TeamMemberUpdate(BaseModel):
    role: str

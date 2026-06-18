from __future__ import annotations

from pydantic import BaseModel, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=2, max_length=160)
    description: str | None = None


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = None


class OrganizationResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None = None
    owner_user_id: str


class OrganizationMemberAdd(BaseModel):
    user_id: str
    role: str = 'member'


class OrganizationMemberUpdate(BaseModel):
    role: str

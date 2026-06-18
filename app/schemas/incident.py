from __future__ import annotations

from pydantic import BaseModel, Field


class IncidentCreate(BaseModel):
    organization_id: str
    service_id: str | None = None
    title: str = Field(min_length=2, max_length=255)
    summary: str | None = None
    severity: str


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    summary: str | None = None
    severity: str | None = None
    status: str | None = None


class IncidentAssignmentRequest(BaseModel):
    assignee_user_id: str


class IncidentCommentCreate(BaseModel):
    body: str = Field(min_length=1)


class IncidentEventCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)


class IncidentTagRequest(BaseModel):
    tag: str = Field(min_length=1, max_length=50)


class AttachmentCreate(BaseModel):
    file_name: str
    file_url: str
    content_type: str | None = None


class PostmortemCreate(BaseModel):
    summary: str
    root_cause: str
    action_items: str | None = None

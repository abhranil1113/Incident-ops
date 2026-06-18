from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel, Field


class AlertSourceCreate(BaseModel):
    organization_id: str
    name: str
    provider: str
    secret_token: str | None = None


class AlertRuleCreate(BaseModel):
    service_id: str
    source_id: str | None = None
    name: str
    expression: str
    severity: str


class AlertRuleUpdate(BaseModel):
    name: str | None = None
    expression: str | None = None
    severity: str | None = None
    is_active: bool | None = None


class AlertWebhookPayload(BaseModel):
    source_id: str | None = None
    service_id: str | None = None
    title: str
    payload_json: str | None = None
    severity: str = 'medium'
    organization_id: str | None = None


class HealthCheckCreate(BaseModel):
    service_id: str
    status_code: int
    is_healthy: bool
    latency_ms: int | None = None
    details: str | None = None


class MetricSummaryResponse(BaseModel):
    active_incidents: int
    triggered_alerts: int
    sent_notifications: int

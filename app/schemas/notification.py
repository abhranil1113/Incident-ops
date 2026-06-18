from __future__ import annotations

from pydantic import BaseModel


class NotificationPreferenceUpdate(BaseModel):
    channel: str
    enabled: bool


class TestNotificationRequest(BaseModel):
    title: str = 'Test Notification'
    message: str = 'IncidentOps dev notification'

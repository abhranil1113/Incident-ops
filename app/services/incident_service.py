from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.db.schema import Incident, IncidentSeverity, IncidentStatus, IncidentEvent, IncidentAssignment, IncidentComment, IncidentTag, Postmortem, AlertEvent, AlertStatus
from app.middleware.metrics import incident_counter, alert_counter
from app.services.notification_service import NotificationService


class IncidentService:
    def __init__(self, db: Session):
        self.db = db
        self.notifications = NotificationService(db)

    def create_incident(self, organization_id: str, service_id: str | None, title: str, summary: str | None, severity: str, created_by_user_id: str | None = None) -> Incident:
        incident = Incident(
            organization_id=organization_id,
            service_id=service_id,
            title=title,
            summary=summary,
            severity=IncidentSeverity(severity),
            status=IncidentStatus.OPEN,
            created_by_user_id=created_by_user_id,
        )
        self.db.add(incident)
        self.db.flush()
        self.db.add(IncidentEvent(incident_id=incident.id, event_type='created', description='Incident created', actor_user_id=created_by_user_id))
        self.db.commit()
        self.db.refresh(incident)
        incident_counter.inc()
        return incident

    def auto_create_from_alert(self, organization_id: str, service_id: str | None, title: str, payload_json: str | None, severity: str) -> tuple[AlertEvent, Incident]:
        incident = self.create_incident(organization_id, service_id, title, payload_json, severity)
        alert = AlertEvent(source_id=None, service_id=service_id, incident_id=incident.id, title=title, payload_json=payload_json, status=AlertStatus.TRIGGERED)
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        alert_counter.inc()
        return alert, incident

    def acknowledge(self, incident: Incident, user_id: str) -> Incident:
        incident.status = IncidentStatus.ACKNOWLEDGED
        incident.acknowledged_at = datetime.now(timezone.utc)
        self.db.add(IncidentEvent(incident_id=incident.id, event_type='acknowledged', description='Incident acknowledged', actor_user_id=user_id))
        self.db.commit(); self.db.refresh(incident)
        return incident

    def resolve(self, incident: Incident, user_id: str) -> Incident:
        incident.status = IncidentStatus.RESOLVED
        incident.resolved_at = datetime.now(timezone.utc)
        self.db.add(IncidentEvent(incident_id=incident.id, event_type='resolved', description='Incident resolved', actor_user_id=user_id))
        self.db.commit(); self.db.refresh(incident)
        return incident

    def close(self, incident: Incident, user_id: str) -> Incident:
        incident.status = IncidentStatus.CLOSED
        incident.closed_at = datetime.now(timezone.utc)
        self.db.add(IncidentEvent(incident_id=incident.id, event_type='closed', description='Incident closed', actor_user_id=user_id))
        self.db.commit(); self.db.refresh(incident)
        return incident

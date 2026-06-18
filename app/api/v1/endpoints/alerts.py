from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import AlertSource, AlertRule, AlertEvent, HealthCheck, ServiceStatusHistory, Incident, Notification, User
from app.schemas.alert import AlertSourceCreate, AlertRuleCreate, AlertRuleUpdate, AlertWebhookPayload, HealthCheckCreate, MetricSummaryResponse
from app.schemas.common import MessageResponse
from app.services.incident_service import IncidentService

router = APIRouter()

@router.post('/sources', status_code=201)
def create_alert_source(payload: AlertSourceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = AlertSource(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get('/sources')
def list_alert_sources(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AlertSource).all()

@router.post('/rules', status_code=201)
def create_alert_rule(payload: AlertRuleCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = AlertRule(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get('/rules')
def list_alert_rules(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AlertRule).all()

@router.patch('/rules/{rule_id}')
def update_alert_rule(rule_id: str, payload: AlertRuleUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = db.get(AlertRule, rule_id)
    if not obj:
        raise HTTPException(status_code=404, detail='Alert rule not found')
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit(); db.refresh(obj)
    return obj

@router.post('/webhook', status_code=201)
def receive_webhook_alert(payload: AlertWebhookPayload, db: Session = Depends(get_db)):
    if not payload.organization_id:
        raise HTTPException(status_code=400, detail='organization_id is required')
    alert, incident = IncidentService(db).auto_create_from_alert(payload.organization_id, payload.service_id, payload.title, payload.payload_json, payload.severity)
    return {'alert': alert, 'incident': incident}

@router.get('/events')
def list_alert_events(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AlertEvent).all()

@router.get('/events/{event_id}')
def get_alert_event(event_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    event = db.get(AlertEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail='Alert event not found')
    return event

@router.post('/health-checks', response_model=MessageResponse)
def record_health_check(payload: HealthCheckCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    hc = HealthCheck(**payload.model_dump())
    db.add(hc)
    db.add(ServiceStatusHistory(service_id=payload.service_id, status='healthy' if payload.is_healthy else 'unhealthy', reason=payload.details))
    db.commit()
    return MessageResponse(message='Health check recorded')

@router.get('/services/{service_id}/status-history')
def get_service_status_history(service_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(ServiceStatusHistory).filter(ServiceStatusHistory.service_id == service_id).order_by(ServiceStatusHistory.created_at.desc()).all()

@router.get('/metrics-summary', response_model=MetricSummaryResponse)
def get_metrics_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return MetricSummaryResponse(
        active_incidents=db.query(func.count(Incident.id)).scalar() or 0,
        triggered_alerts=db.query(func.count(AlertEvent.id)).scalar() or 0,
        sent_notifications=db.query(func.count(Notification.id)).scalar() or 0,
    )

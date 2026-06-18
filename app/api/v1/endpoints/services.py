from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import Service, ServiceOwnership, HealthCheck, ServiceStatusHistory, User
from app.schemas.service import ServiceCreate, ServiceUpdate, ServiceOwnershipAssign, ServiceHealthSummary
from app.schemas.common import MessageResponse

router = APIRouter()

@router.post('', status_code=201)
def create_service(payload: ServiceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = Service(**payload.model_dump())
    db.add(service); db.commit(); db.refresh(service)
    return service

@router.get('')
def list_services(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Service).all()

@router.get('/{service_id}')
def get_service(service_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail='Service not found')
    return service

@router.patch('/{service_id}')
def update_service(service_id: str, payload: ServiceUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail='Service not found')
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(service, key, value)
    db.commit(); db.refresh(service)
    return service

@router.delete('/{service_id}', response_model=MessageResponse)
def delete_service(service_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail='Service not found')
    db.delete(service); db.commit()
    return MessageResponse(message='Service deleted')

@router.post('/{service_id}/ownerships', response_model=MessageResponse)
def assign_team_ownership(service_id: str, payload: ServiceOwnershipAssign, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ownership = ServiceOwnership(service_id=service_id, team_id=payload.team_id, is_primary=payload.is_primary)
    db.add(ownership); db.commit()
    return MessageResponse(message='Service ownership assigned')

@router.patch('/{service_id}/environment', response_model=MessageResponse)
def update_service_environment(service_id: str, payload: ServiceUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail='Service not found')
    service.environment_id = payload.environment_id
    db.commit()
    return MessageResponse(message='Service environment updated')

@router.get('/{service_id}/health-summary', response_model=ServiceHealthSummary)
def get_service_health_summary(service_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    checks = db.query(HealthCheck).filter(HealthCheck.service_id == service_id).all()
    latest = db.query(ServiceStatusHistory).filter(ServiceStatusHistory.service_id == service_id).order_by(ServiceStatusHistory.created_at.desc()).first()
    return ServiceHealthSummary(service_id=service_id, latest_status=latest.status if latest else 'unknown', checks_last_24h=len(checks))

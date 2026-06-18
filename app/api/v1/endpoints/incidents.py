from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import Incident, IncidentComment, IncidentEvent, IncidentTag, IncidentAttachment, IncidentAssignment, Postmortem, User
from app.schemas.incident import IncidentCreate, IncidentUpdate, IncidentAssignmentRequest, IncidentCommentCreate, IncidentEventCreate, IncidentTagRequest, AttachmentCreate, PostmortemCreate
from app.schemas.common import MessageResponse
from app.services.incident_service import IncidentService

router = APIRouter()

@router.post('', status_code=201)
def create_incident(payload: IncidentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return IncidentService(db).create_incident(payload.organization_id, payload.service_id, payload.title, payload.summary, payload.severity, current_user.id)

@router.post('/auto-from-alert', status_code=201)
def auto_create_incident(payload: IncidentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    alert, incident = IncidentService(db).auto_create_from_alert(payload.organization_id, payload.service_id, payload.title, payload.summary, payload.severity)
    return {'alert': alert, 'incident': incident}

@router.get('')
def list_incidents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Incident).all()

@router.get('/{incident_id}')
def get_incident(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail='Incident not found')
    return incident

@router.patch('/{incident_id}')
def update_incident(incident_id: str, payload: IncidentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail='Incident not found')
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(incident, k, v)
    db.commit(); db.refresh(incident)
    return incident

@router.post('/{incident_id}/acknowledge')
def acknowledge_incident(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail='Incident not found')
    return IncidentService(db).acknowledge(incident, current_user.id)

@router.post('/{incident_id}/resolve')
def resolve_incident(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail='Incident not found')
    return IncidentService(db).resolve(incident, current_user.id)

@router.post('/{incident_id}/close')
def close_incident(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail='Incident not found')
    return IncidentService(db).close(incident, current_user.id)

@router.post('/{incident_id}/assignments', response_model=MessageResponse)
def assign_incident(incident_id: str, payload: IncidentAssignmentRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = IncidentAssignment(incident_id=incident_id, assignee_user_id=payload.assignee_user_id, assigned_by_user_id=current_user.id)
    db.add(obj); db.commit()
    return MessageResponse(message='Incident assigned')

@router.post('/{incident_id}/events', response_model=MessageResponse)
def add_timeline_event(incident_id: str, payload: IncidentEventCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = IncidentEvent(incident_id=incident_id, event_type=payload.event_type, description=payload.description, actor_user_id=current_user.id)
    db.add(obj); db.commit()
    return MessageResponse(message='Incident event added')

@router.post('/{incident_id}/comments', response_model=MessageResponse)
def add_comment(incident_id: str, payload: IncidentCommentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(IncidentComment(incident_id=incident_id, user_id=current_user.id, body=payload.body)); db.commit()
    return MessageResponse(message='Comment added')

@router.get('/{incident_id}/comments')
def list_comments(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(IncidentComment).filter(IncidentComment.incident_id == incident_id).all()

@router.post('/{incident_id}/tags', response_model=MessageResponse)
def add_tag(incident_id: str, payload: IncidentTagRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(IncidentTag(incident_id=incident_id, tag=payload.tag)); db.commit()
    return MessageResponse(message='Tag added')

@router.delete('/{incident_id}/tags/{tag}', response_model=MessageResponse)
def remove_tag(incident_id: str, tag: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(IncidentTag).filter(IncidentTag.incident_id == incident_id, IncidentTag.tag == tag).first()
    if not row:
        raise HTTPException(status_code=404, detail='Tag not found')
    db.delete(row); db.commit(); return MessageResponse(message='Tag removed')

@router.post('/{incident_id}/attachments', response_model=MessageResponse)
def upload_attachment_metadata(incident_id: str, payload: AttachmentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(IncidentAttachment(incident_id=incident_id, **payload.model_dump())); db.commit()
    return MessageResponse(message='Attachment metadata recorded')

@router.post('/{incident_id}/postmortem', response_model=MessageResponse)
def create_postmortem(incident_id: str, payload: PostmortemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Postmortem).filter(Postmortem.incident_id == incident_id).first()
    if existing:
        raise HTTPException(status_code=400, detail='Postmortem already exists')
    db.add(Postmortem(incident_id=incident_id, **payload.model_dump())); db.commit()
    return MessageResponse(message='Postmortem created')

@router.get('/{incident_id}/postmortem')
def get_postmortem(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pm = db.query(Postmortem).filter(Postmortem.incident_id == incident_id).first()
    if not pm:
        raise HTTPException(status_code=404, detail='Postmortem not found')
    return pm

@router.patch('/{incident_id}/postmortem', response_model=MessageResponse)
def update_postmortem(incident_id: str, payload: PostmortemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pm = db.query(Postmortem).filter(Postmortem.incident_id == incident_id).first()
    if not pm:
        raise HTTPException(status_code=404, detail='Postmortem not found')
    for k, v in payload.model_dump().items():
        setattr(pm, k, v)
    db.commit()
    return MessageResponse(message='Postmortem updated')

@router.post('/escalations', response_model=MessageResponse)
def create_escalation_policy(payload: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.db.schema import IncidentEscalation
    db.add(IncidentEscalation(policy_name=payload.get('policy_name', 'default'), level_no=payload.get('level_no', 1), target=payload.get('target', 'oncall@example.com')))
    db.commit(); return MessageResponse(message='Escalation policy created')

@router.get('/escalations')
def list_escalation_policies(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.db.schema import IncidentEscalation
    return db.query(IncidentEscalation).filter(IncidentEscalation.incident_id.is_(None)).all()

@router.patch('/escalations/{escalation_id}', response_model=MessageResponse)
def update_escalation_policy(escalation_id: str, payload: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.db.schema import IncidentEscalation
    esc = db.get(IncidentEscalation, escalation_id)
    if not esc:
        raise HTTPException(status_code=404, detail='Escalation policy not found')
    for k, v in payload.items():
        if hasattr(esc, k): setattr(esc, k, v)
    db.commit(); return MessageResponse(message='Escalation policy updated')

@router.post('/{incident_id}/escalations/trigger', response_model=MessageResponse)
def trigger_escalation(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import datetime, timezone
    from app.db.schema import IncidentEscalation
    esc = IncidentEscalation(incident_id=incident_id, policy_name='auto', level_no=1, target='oncall@example.com', triggered_at=datetime.now(timezone.utc))
    db.add(esc); db.commit(); return MessageResponse(message='Escalation triggered')

@router.get('/{incident_id}/escalations')
def list_escalation_events(incident_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.db.schema import IncidentEscalation
    return db.query(IncidentEscalation).filter(IncidentEscalation.incident_id == incident_id).all()

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import Organization, User, NotificationPreference, NotificationChannel
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse, OrganizationMemberAdd, OrganizationMemberUpdate
from app.schemas.common import MessageResponse

router = APIRouter()
_org_members: dict[str, dict[str, str]] = {}

@router.post('', response_model=OrganizationResponse, status_code=201)
def create_organization(payload: OrganizationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = Organization(name=payload.name, slug=payload.slug, description=payload.description, owner_user_id=current_user.id)
    db.add(org)
    db.commit(); db.refresh(org)
    _org_members.setdefault(org.id, {})[current_user.id] = 'owner'
    for channel in NotificationChannel:
        db.add(NotificationPreference(user_id=current_user.id, channel=channel, enabled=True))
    db.commit()
    return OrganizationResponse(id=org.id, name=org.name, slug=org.slug, description=org.description, owner_user_id=org.owner_user_id)

@router.get('', response_model=list[OrganizationResponse])
def list_organizations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orgs = db.query(Organization).all()
    return [OrganizationResponse(id=o.id, name=o.name, slug=o.slug, description=o.description, owner_user_id=o.owner_user_id) for o in orgs]

@router.get('/{org_id}', response_model=OrganizationResponse)
def get_organization(org_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = db.get(Organization, org_id)
    if not org:
        raise HTTPException(status_code=404, detail='Organization not found')
    return OrganizationResponse(id=org.id, name=org.name, slug=org.slug, description=org.description, owner_user_id=org.owner_user_id)

@router.patch('/{org_id}', response_model=OrganizationResponse)
def update_organization(org_id: str, payload: OrganizationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = db.get(Organization, org_id)
    if not org:
        raise HTTPException(status_code=404, detail='Organization not found')
    if payload.name is not None:
        org.name = payload.name
    if payload.description is not None:
        org.description = payload.description
    db.commit(); db.refresh(org)
    return OrganizationResponse(id=org.id, name=org.name, slug=org.slug, description=org.description, owner_user_id=org.owner_user_id)

@router.post('/{org_id}/members', response_model=MessageResponse)
def add_member(org_id: str, payload: OrganizationMemberAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.get(Organization, org_id):
        raise HTTPException(status_code=404, detail='Organization not found')
    if not db.get(User, payload.user_id):
        raise HTTPException(status_code=404, detail='User not found')
    _org_members.setdefault(org_id, {})[payload.user_id] = payload.role
    return MessageResponse(message='Member added')

@router.delete('/{org_id}/members/{user_id}', response_model=MessageResponse)
def remove_member(org_id: str, user_id: str, current_user: User = Depends(get_current_user)):
    _org_members.setdefault(org_id, {}).pop(user_id, None)
    return MessageResponse(message='Member removed')

@router.get('/{org_id}/members')
def list_members(org_id: str, current_user: User = Depends(get_current_user)):
    return {'organization_id': org_id, 'members': _org_members.get(org_id, {})}

@router.patch('/{org_id}/members/{user_id}', response_model=MessageResponse)
def update_member_role(org_id: str, user_id: str, payload: OrganizationMemberUpdate, current_user: User = Depends(get_current_user)):
    members = _org_members.setdefault(org_id, {})
    if user_id not in members:
        raise HTTPException(status_code=404, detail='Member not found')
    members[user_id] = payload.role
    return MessageResponse(message='Member role updated')

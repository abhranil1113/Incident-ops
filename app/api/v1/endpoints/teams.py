from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import Team, TeamMember, User
from app.schemas.team import TeamCreate, TeamUpdate, TeamMemberAdd, TeamMemberUpdate
from app.schemas.common import MessageResponse

router = APIRouter()

@router.post('', status_code=201)
def create_team(payload: TeamCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    team = Team(organization_id=payload.organization_id, name=payload.name, description=payload.description)
    db.add(team)
    db.commit(); db.refresh(team)
    return team

@router.get('')
def list_teams(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Team).all()

@router.get('/{team_id}')
def get_team(team_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail='Team not found')
    return team

@router.patch('/{team_id}')
def update_team(team_id: str, payload: TeamUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail='Team not found')
    if payload.name is not None:
        team.name = payload.name
    if payload.description is not None:
        team.description = payload.description
    db.commit(); db.refresh(team)
    return team

@router.delete('/{team_id}', response_model=MessageResponse)
def delete_team(team_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail='Team not found')
    db.delete(team); db.commit()
    return MessageResponse(message='Team deleted')

@router.post('/{team_id}/members', response_model=MessageResponse)
def add_team_member(team_id: str, payload: TeamMemberAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail='Team not found')
    member = TeamMember(team_id=team_id, user_id=payload.user_id, role=payload.role)
    db.add(member); db.commit()
    return MessageResponse(message='Team member added')

@router.delete('/{team_id}/members/{user_id}', response_model=MessageResponse)
def remove_team_member(team_id: str, user_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    member = db.query(TeamMember).filter(TeamMember.team_id == team_id, TeamMember.user_id == user_id).first()
    if not member:
        raise HTTPException(status_code=404, detail='Team member not found')
    db.delete(member); db.commit()
    return MessageResponse(message='Team member removed')

@router.get('/{team_id}/members')
def list_team_members(team_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(TeamMember).filter(TeamMember.team_id == team_id).all()

@router.patch('/{team_id}/members/{user_id}', response_model=MessageResponse)
def update_team_member(team_id: str, user_id: str, payload: TeamMemberUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    member = db.query(TeamMember).filter(TeamMember.team_id == team_id, TeamMember.user_id == user_id).first()
    if not member:
        raise HTTPException(status_code=404, detail='Team member not found')
    member.role = payload.role
    db.commit()
    return MessageResponse(message='Team member role updated')

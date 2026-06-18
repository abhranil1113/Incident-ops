from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import User, UserSession
from app.schemas.auth import SignupRequest, LoginRequest, TokenResponse, UserResponse, UpdateProfileRequest, ChangePasswordRequest, SessionResponse
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService
from app.core.security import verify_password, get_password_hash

router = APIRouter()

@router.post('/signup', response_model=UserResponse, status_code=201)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    user = AuthService(db).signup(payload.name, payload.email, payload.password)
    return UserResponse(id=user.id, name=user.name, email=user.email, role=user.role.value, is_active=user.is_active)

@router.post('/login', response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    access_token, refresh_token = AuthService(db).login(payload.email, payload.password, request.headers.get('user-agent'), request.client.host if request.client else None)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)

@router.post('/logout', response_model=MessageResponse)
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    latest = db.query(UserSession).filter(UserSession.user_id == current_user.id, UserSession.revoked_at.is_(None)).order_by(UserSession.created_at.desc()).first()
    if latest:
        from datetime import datetime, timezone
        latest.revoked_at = datetime.now(timezone.utc)
        db.commit()
    return MessageResponse(message='Logged out successfully')

@router.get('/me', response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return UserResponse(id=current_user.id, name=current_user.name, email=current_user.email, role=current_user.role.value, is_active=current_user.is_active)

@router.patch('/me', response_model=UserResponse)
def update_profile(payload: UpdateProfileRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    current_user.name = payload.name
    db.commit(); db.refresh(current_user)
    return UserResponse(id=current_user.id, name=current_user.name, email=current_user.email, role=current_user.role.value, is_active=current_user.is_active)

@router.post('/change-password', response_model=MessageResponse)
def change_password(payload: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail='Old password is incorrect')
    current_user.password_hash = get_password_hash(payload.new_password)
    db.commit()
    return MessageResponse(message='Password changed successfully')

@router.get('/sessions', response_model=list[SessionResponse])
def list_sessions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(UserSession).filter(UserSession.user_id == current_user.id).order_by(UserSession.created_at.desc()).all()
    return [SessionResponse(id=s.id, expires_at=s.expires_at, revoked_at=s.revoked_at, user_agent=s.user_agent, ip_address=s.ip_address) for s in sessions]

@router.delete('/sessions/{session_id}', response_model=MessageResponse)
def revoke_session(session_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import datetime, timezone
    session = db.get(UserSession, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail='Session not found')
    session.revoked_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message='Session revoked')

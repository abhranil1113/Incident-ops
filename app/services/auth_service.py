from __future__ import annotations

from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, create_refresh_token, get_password_hash, token_fingerprint, verify_password
from app.db.schema import User, UserRole, UserSession, AuditLog, AuditAction

settings = get_settings()


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def signup(self, name: str, email: str, password: str) -> User:
        existing = self.db.query(User).filter(User.email == email).first()
        if existing:
            raise HTTPException(status_code=400, detail='Email already registered')
        user = User(name=name, email=email, password_hash=get_password_hash(password), role=UserRole.MEMBER)
        self.db.add(user)
        self.db.flush()
        self.db.add(AuditLog(user_id=user.id, action=AuditAction.CREATE, entity_type='user', entity_id=user.id))
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, email: str, password: str, user_agent: str | None = None, ip_address: str | None = None) -> tuple[str, str]:
        user = self.db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        session = UserSession(
            user_id=user.id,
            token_hash=token_fingerprint(access_token),
            refresh_token_hash=token_fingerprint(refresh_token),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.add(session)
        self.db.add(AuditLog(user_id=user.id, action=AuditAction.LOGIN, entity_type='session', entity_id=session.id))
        self.db.commit()
        return access_token, refresh_token

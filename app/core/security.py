from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt, JWTError
from passlib.context import CryptContext
import hashlib

from app.core.config import get_settings

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(subject: str, expires_minutes: int | None = None, extra: dict[str, Any] | None = None) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode: dict[str, Any] = {'sub': subject, 'exp': expire, 'type': 'access'}
    if extra:
        to_encode.update(extra)
    return jwt.encode(to_encode, settings.SESSION_HASH_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({'sub': subject, 'exp': expire, 'type': 'refresh'}, settings.SESSION_HASH_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(token, settings.SESSION_HASH_SECRET, algorithms=[settings.JWT_ALGORITHM])


def token_fingerprint(token: str) -> str:
    settings = get_settings()
    return hashlib.sha256(f'{settings.SESSION_HASH_SECRET}:{token}'.encode()).hexdigest()

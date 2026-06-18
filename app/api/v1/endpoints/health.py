from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

from app.db.database import get_db
from app.middleware.metrics import metrics_response

router = APIRouter()

@router.get('/health')
def health(db: Session = Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status': 'ok'}

@router.get('/health/live')
def health_live():
    return {'status': 'live'}

@router.get('/health/ready')
def health_ready(db: Session = Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status': 'ready'}

@router.get('/metrics')
def metrics():
    return metrics_response()

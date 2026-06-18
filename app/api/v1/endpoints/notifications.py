from __future__ import annotations

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.database import get_db
from app.db.schema import Notification, NotificationPreference, RealtimeEvent, User, NotificationChannel
from app.schemas.notification import NotificationPreferenceUpdate, TestNotificationRequest
from app.schemas.common import MessageResponse
from app.services.notification_service import NotificationService

router = APIRouter()
settings = get_settings()

@router.get('')
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).all()

@router.post('/{notification_id}/read', response_model=MessageResponse)
def mark_notification_read(notification_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    notification = db.get(Notification, notification_id)
    if not notification or notification.user_id != current_user.id:
        raise HTTPException(status_code=404, detail='Notification not found')
    notification.read_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message='Notification marked as read')

@router.post('/read-all', response_model=MessageResponse)
def mark_all_notifications_read(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter(Notification.user_id == current_user.id, Notification.read_at.is_(None)).all()
    for row in rows:
        row.read_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message='All notifications marked as read')

@router.get('/preferences')
def get_preferences(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(NotificationPreference).filter(NotificationPreference.user_id == current_user.id).all()

@router.put('/preferences', response_model=MessageResponse)
def update_preferences(payload: NotificationPreferenceUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.query(NotificationPreference).filter(NotificationPreference.user_id == current_user.id, NotificationPreference.channel == payload.channel).first()
    if pref:
        pref.enabled = payload.enabled
    else:
        pref = NotificationPreference(user_id=current_user.id, channel=NotificationChannel(payload.channel), enabled=payload.enabled)
        db.add(pref)
    db.commit()
    return MessageResponse(message='Notification preference updated')

@router.post('/trigger-test', response_model=MessageResponse)
def trigger_test_notification(payload: TestNotificationRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not settings.ENABLE_DEV_NOTIFICATION_TRIGGER:
        raise HTTPException(status_code=403, detail='Dev notification trigger disabled')
    NotificationService(db).create_and_emit(current_user.id, payload.title, payload.message, {'source': 'dev-endpoint'})
    return MessageResponse(message='Test notification triggered')

@router.get('/events')
def list_realtime_events(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(RealtimeEvent).filter((RealtimeEvent.user_id == current_user.id) | (RealtimeEvent.user_id.is_(None))).order_by(RealtimeEvent.created_at.desc()).all()

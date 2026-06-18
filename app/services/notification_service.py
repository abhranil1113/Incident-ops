from __future__ import annotations

import json
from sqlalchemy.orm import Session
from app.db.schema import Notification, NotificationChannel, NotificationStatus, NotificationDelivery, RealtimeEvent
from app.sockets.manager import sio
from app.middleware.metrics import notification_counter


class NotificationService:
    def __init__(self, db: Session):
        self.db = db

    def create_and_emit(self, user_id: str, title: str, message: str, data: dict | None = None) -> Notification:
        notification = Notification(
            user_id=user_id,
            channel=NotificationChannel.SOCKET,
            title=title,
            message=message,
            data_json=json.dumps(data or {}),
            status=NotificationStatus.SENT,
        )
        self.db.add(notification)
        self.db.flush()
        delivery = NotificationDelivery(notification_id=notification.id, channel=NotificationChannel.SOCKET, status=NotificationStatus.SENT)
        self.db.add(delivery)
        event = RealtimeEvent(user_id=user_id, room=f'user:{user_id}', event_name='notification', payload_json=json.dumps({'title': title, 'message': message, 'data': data or {}}))
        self.db.add(event)
        self.db.commit()
        notification_counter.inc()
        try:
            import asyncio
            asyncio.create_task(sio.emit('notification', {'title': title, 'message': message, 'data': data or {}}, room=f'user:{user_id}'))
        except RuntimeError:
            pass
        return notification

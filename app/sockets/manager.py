from __future__ import annotations

from fastapi import HTTPException
import socketio
from jose import JWTError
from app.core.security import decode_token

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')


@sio.event
async def connect(sid, environ, auth):
    token = None
    if isinstance(auth, dict):
        token = auth.get('token')
    if not token:
        raise ConnectionRefusedError('Missing token')
    try:
        payload = decode_token(token)
        user_id = payload.get('sub')
        if not user_id:
            raise JWTError('Missing sub')
    except JWTError as exc:
        raise ConnectionRefusedError('Invalid token') from exc
    await sio.save_session(sid, {'user_id': user_id})
    await sio.enter_room(sid, f'user:{user_id}')


@sio.event
async def disconnect(sid):
    return None


@sio.event
async def join_room(sid, data):
    room = data.get('room')
    if room:
        await sio.enter_room(sid, room)
        await sio.emit('room.joined', {'room': room}, to=sid)

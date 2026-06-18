from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from socketio import ASGIApp

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.database import init_db
from app.middleware.metrics import metrics_middleware
from app.middleware.request_logging import request_logging_middleware
from app.sockets.manager import sio

settings = get_settings()
configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.middleware('http')(request_logging_middleware)
app.middleware('http')(metrics_middleware)
app.include_router(api_router, prefix=settings.API_PREFIX)

socket_app = ASGIApp(sio, app, socketio_path='socket.io')

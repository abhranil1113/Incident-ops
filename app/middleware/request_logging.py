from __future__ import annotations

from fastapi import Request
from app.core.logging import get_logger

logger = get_logger('request')


async def request_logging_middleware(request: Request, call_next):
    logger.info('request.started', method=request.method, path=request.url.path)
    response = await call_next(request)
    logger.info('request.completed', method=request.method, path=request.url.path, status=response.status_code)
    return response

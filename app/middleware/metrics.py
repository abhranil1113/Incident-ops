from __future__ import annotations

import time
from fastapi import Request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

request_counter = Counter('incidentops_http_requests_total', 'Total HTTP requests', ['method', 'path', 'status'])
request_latency = Histogram('incidentops_http_request_latency_seconds', 'Request latency', ['method', 'path'])
incident_counter = Counter('incidentops_incidents_created_total', 'Total incidents created')
alert_counter = Counter('incidentops_alerts_received_total', 'Total alerts received')
notification_counter = Counter('incidentops_notifications_sent_total', 'Total notifications sent')


async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    path = request.url.path
    request_counter.labels(request.method, path, response.status_code).inc()
    request_latency.labels(request.method, path).observe(elapsed)
    return response


def metrics_response() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

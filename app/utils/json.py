from __future__ import annotations

import json
from decimal import Decimal
from datetime import datetime


def default_json_serializer(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f'Object of type {type(value).__name__} is not JSON serializable')


def dumps(data) -> str:
    return json.dumps(data, default=default_json_serializer)

from __future__ import annotations

from app.core.config import get_settings


def should_run_background_jobs() -> bool:
    return get_settings().RUN_BACKGROUND_JOBS

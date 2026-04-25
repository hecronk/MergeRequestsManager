from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "mr_manager",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.mr_tasks"],
)

celery_app.conf.beat_schedule = {
    "check-sla-every-5-minutes": {
        "task": "app.tasks.mr_tasks.check_sla_and_notify",
        "schedule": crontab(minute="*/5"),
    },
}

celery_app.conf.timezone = "Europe/Moscow"
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]

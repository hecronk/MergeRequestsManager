from __future__ import annotations

from app.tasks.celery_app import celery_app

if __name__ == "__main__":
    celery_app.start()

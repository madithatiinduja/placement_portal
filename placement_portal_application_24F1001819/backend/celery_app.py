"""Celery app for scheduled and async jobs."""
from celery import Celery
from backend import config

celery_app = Celery(
    "placement_portal",
    broker=config.CELERY_BROKER_URL,
    backend=config.CELERY_RESULT_BACKEND,
    include=["backend.tasks.reminders", "backend.tasks.reports", "backend.tasks.export"],
)
celery_app.conf.update(
    timezone="UTC",
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
)
# Daily at 9 AM
celery_app.conf.beat_schedule = {
    "daily-reminders": {
        "task": "backend.tasks.reminders.send_daily_reminders",
        "schedule": celery_app.crontab(hour=9, minute=0),
    },
    "monthly-report": {
        "task": "backend.tasks.reports.send_monthly_report",
        "schedule": celery_app.crontab(day_of_month=1, hour=8, minute=0),
    },
}

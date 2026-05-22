from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("analytics_platform", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.beat_schedule = {
    "evaluate-alerts-every-minute": {
        "task": "app.worker.evaluate_alerts",
        "schedule": 60.0,
    },
    "generate-reports-every-hour": {
        "task": "app.worker.generate_due_reports",
        "schedule": 3600.0,
    },
}


@celery_app.task(name="app.worker.evaluate_alerts", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def evaluate_alerts() -> str:
    return "Alert evaluation task placeholder. Production version calls alert service per active rule."


@celery_app.task(name="app.worker.generate_due_reports", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def generate_due_reports() -> str:
    return "Report generation task placeholder. Production version renders dashboard snapshots."

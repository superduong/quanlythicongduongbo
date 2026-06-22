"""Celery background tasks for BOQ import."""

from celery import Celery

from rcpm_common.config import get_settings

settings = get_settings()

celery_app = Celery(
    "boq-service",
    broker=settings.celery_broker_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_boq_import(self, import_id: str, file_path: str, project_id: str, user_id: str):
    """Async BOQ import - called from upload endpoint."""
    import asyncio

    from app.services.import_worker import run_import

    try:
        asyncio.get_event_loop().run_until_complete(
            run_import(import_id, file_path, project_id, user_id)
        )
    except Exception as exc:
        raise self.retry(exc=exc)

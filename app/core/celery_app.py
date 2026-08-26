from celery import Celery
from app.core.config import get_settings
s=get_settings()
celery_app=Celery('legal_rag', broker=s.celery_broker_url, backend=s.celery_result_backend, include=['app.tasks.ingestion'])
celery_app.conf.beat_schedule={"refresh-idf-cache-every-10-minutes":{"task":"app.tasks.ingestion.refresh_idf_cache_task","schedule":600.0}}
celery_app.conf.update(task_serializer='json',accept_content=['json'],result_serializer='json',timezone='Asia/Kolkata',enable_utc=True,task_track_started=True)

from celery import Celery
from celery.schedules import crontab
import os

app = Celery(
    "finanalyst",
    broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2"),
    include=[
        "workers.tasks.ingestion",
        "workers.tasks.indicators",
        "workers.tasks.sentiment",
    ],
)

app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
)

# ── Periodic task schedule ────────────────────────────────────────────────────
app.conf.beat_schedule = {
    # Refresh price candles + publish live quotes every 60 seconds
    "refresh-prices": {
        "task": "workers.tasks.ingestion.refresh_prices",
        "schedule": 60.0,
    },
    # Scrape news every 30 minutes
    "scrape-news": {
        "task": "workers.tasks.ingestion.scrape_news",
        "schedule": crontab(minute="*/30"),
    },
    # Recompute technical indicators every 15 minutes
    "compute-indicators": {
        "task": "workers.tasks.indicators.compute_all_indicators",
        "schedule": crontab(minute="*/15"),
    },
    # Regenerate predictions every hour
    "run-predictions": {
        "task": "workers.tasks.ingestion.run_all_predictions",
        "schedule": crontab(minute=0),
    },
}

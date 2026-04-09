"""Thin wrapper to trigger prediction inference via Celery."""
from workers.tasks.ingestion import run_prediction_for_symbol  # type: ignore[import]


def trigger_prediction(symbol: str, horizon: str = "1d") -> str:
    """Enqueue a prediction task and return the Celery task ID."""
    result = run_prediction_for_symbol.delay(symbol, horizon)
    return result.id

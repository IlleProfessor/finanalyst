"""
FinBERT sentiment scoring for news articles.

Model: ProsusAI/finbert  (HuggingFace, free, financial domain)
Runs on CPU at ~200ms/article. GPU will auto-detect if available.
"""
import logging

from workers.celery_app import app

logger = logging.getLogger(__name__)

_pipeline = None  # Lazy-load to avoid slow import at worker startup


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        _pipeline = pipeline(
            "text-classification",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert",
            return_all_scores=False,
        )
    return _pipeline


LABEL_MAP = {"positive": "positive", "negative": "negative", "neutral": "neutral"}


@app.task(name="workers.tasks.sentiment.score_pending_articles", bind=True, max_retries=2)
def score_pending_articles(self):
    """Score all NewsArticle rows that don't yet have a sentiment label."""
    from workers.tasks.ingestion import _get_db_sync
    from app.models.news import NewsArticle

    session = _get_db_sync()
    try:
        unscored = (
            session.query(NewsArticle)
            .filter(NewsArticle.sentiment_label.is_(None))
            .limit(100)
            .all()
        )
        if not unscored:
            return

        nlp = _get_pipeline()
        texts = [f"{a.headline}. {a.summary or ''}"[:512] for a in unscored]
        results = nlp(texts)

        for article, result in zip(unscored, results):
            label = LABEL_MAP.get(result["label"].lower(), "neutral")
            article.sentiment_label = label
            article.sentiment_score = round(float(result["score"]), 4)

        session.commit()
        logger.info("Scored %d articles", len(unscored))

        # Aggregate into symbol_sentiment table
        _aggregate_symbol_sentiment(session)

        # If more unscored articles remain, chain another task
        if len(unscored) == 100:
            score_pending_articles.delay()
    except Exception as exc:
        session.rollback()
        logger.error("Sentiment scoring failed: %s", exc)
        raise self.retry(exc=exc, countdown=120)
    finally:
        session.close()


def _aggregate_symbol_sentiment(session):
    """Roll up per-article sentiment into hourly symbol_sentiment rows."""
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import func
    from app.models.news import NewsArticle, SymbolSentiment

    since = datetime.now(timezone.utc) - timedelta(hours=2)
    articles = (
        session.query(NewsArticle)
        .filter(NewsArticle.published_at >= since, NewsArticle.sentiment_label.isnot(None))
        .all()
    )

    # Group by symbol
    symbol_data: dict[str, list] = {}
    for a in articles:
        for sym in (a.related_symbols or []):
            symbol_data.setdefault(sym, []).append(a)

    now_hour = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    for sym, sym_articles in symbol_data.items():
        scores = [a.sentiment_score for a in sym_articles if a.sentiment_score is not None]
        row = SymbolSentiment(
            time=now_hour,
            symbol=sym,
            sentiment_avg=round(sum(scores) / len(scores), 4) if scores else None,
            article_count=len(sym_articles),
            positive_count=sum(1 for a in sym_articles if a.sentiment_label == "positive"),
            negative_count=sum(1 for a in sym_articles if a.sentiment_label == "negative"),
            neutral_count=sum(1 for a in sym_articles if a.sentiment_label == "neutral"),
        )
        session.merge(row)
    session.commit()

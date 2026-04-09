"""
Price ingestion and news scraping tasks.

Price flow:
  yfinance poll → write OHLCV to DB → Redis PUBLISH prices:{symbol}

News flow:
  NewsAPI + RSS → deduplicate → queue sentiment task
"""
import asyncio
import json
import logging
from datetime import datetime, timedelta, timezone

import yfinance as yf
import redis

from workers.celery_app import app
from app.core.config import settings

logger = logging.getLogger(__name__)

# Tracked symbols — in production, load dynamically from watchlist_symbols table
DEFAULT_SYMBOLS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "JPM", "V", "NFLX"]

_redis = redis.from_url(settings.redis_url, decode_responses=True)


def _get_db_sync():
    """Return a synchronous SQLAlchemy session for use inside Celery tasks."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine = create_engine(settings.sync_database_url, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    return Session()


@app.task(name="workers.tasks.ingestion.refresh_prices", bind=True, max_retries=3)
def refresh_prices(self):
    """Fetch latest 1-day candles for all tracked symbols and publish live prices."""
    session = _get_db_sync()
    try:
        from app.models.stock import StockCandle
        tickers = yf.download(
            tickers=DEFAULT_SYMBOLS,
            period="5d",
            interval="1d",
            auto_adjust=True,
            progress=False,
            group_by="ticker",
        )
        for symbol in DEFAULT_SYMBOLS:
            try:
                df = tickers[symbol] if len(DEFAULT_SYMBOLS) > 1 else tickers
                df = df.dropna(subset=["Close"])
                for ts, row in df.iterrows():
                    candle = StockCandle(
                        time=ts.to_pydatetime().replace(tzinfo=timezone.utc),
                        symbol=symbol,
                        interval="1d",
                        open=float(row["Open"]),
                        high=float(row["High"]),
                        low=float(row["Low"]),
                        close=float(row["Close"]),
                        volume=int(row["Volume"]),
                    )
                    session.merge(candle)

                # Publish latest price to Redis
                latest_close = float(df["Close"].iloc[-1])
                payload = json.dumps({"symbol": symbol, "price": latest_close, "ts": datetime.now(timezone.utc).isoformat()})
                _redis.publish(f"prices:{symbol}", payload)
            except Exception as exc:
                logger.warning("Failed to process %s: %s", symbol, exc)

        session.commit()
        logger.info("Refreshed prices for %d symbols", len(DEFAULT_SYMBOLS))
    except Exception as exc:
        session.rollback()
        logger.error("refresh_prices failed: %s", exc)
        raise self.retry(exc=exc, countdown=30)
    finally:
        session.close()


@app.task(name="workers.tasks.ingestion.scrape_news", bind=True, max_retries=3)
def scrape_news(self):
    """Fetch news from NewsAPI and RSS feeds, deduplicate, store raw articles."""
    session = _get_db_sync()
    try:
        from app.models.news import NewsArticle
        from app.services.news_service import fetch_newsapi, fetch_rss

        RSS_FEEDS = [
            ("https://feeds.reuters.com/reuters/businessNews", "Reuters"),
            ("https://www.cnbc.com/id/100003114/device/rss/rss.html", "CNBC"),
            ("https://feeds.finance.yahoo.com/rss/2.0/headline", "Yahoo Finance"),
        ]

        all_articles = asyncio.run(fetch_newsapi("stock market finance")) + sum(
            [asyncio.run(fetch_rss(url, name)) for url, name in RSS_FEEDS], []
        )

        new_count = 0
        for article_data in all_articles:
            if session.query(NewsArticle).filter_by(url_hash=article_data["url_hash"]).first():
                continue
            article = NewsArticle(**{k: v for k, v in article_data.items() if k != "sentiment_label"})
            session.add(article)
            new_count += 1

        session.commit()
        logger.info("Stored %d new articles", new_count)

        # Queue sentiment scoring for unscored articles
        from workers.tasks.sentiment import score_pending_articles
        score_pending_articles.delay()
    except Exception as exc:
        session.rollback()
        logger.error("scrape_news failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)
    finally:
        session.close()


@app.task(name="workers.tasks.ingestion.run_all_predictions")
def run_all_predictions():
    """Trigger prediction for every tracked symbol."""
    for symbol in DEFAULT_SYMBOLS:
        run_prediction_for_symbol.delay(symbol, "1d")


@app.task(name="workers.tasks.ingestion.run_prediction_for_symbol", bind=True, max_retries=2)
def run_prediction_for_symbol(self, symbol: str, horizon: str = "1d"):
    """Run ML inference for a single symbol and store the result."""
    try:
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../ml"))
        from ml.models.price_predictor import PricePredictor  # type: ignore[import]

        session = _get_db_sync()
        predictor = PricePredictor()
        result = predictor.predict(symbol, horizon)

        from app.models.prediction import Prediction
        pred = Prediction(
            symbol=symbol,
            interval="1d",
            horizon=horizon,
            model_version=result["model_version"],
            predicted_price=result.get("predicted_price"),
            predicted_direction=result.get("direction"),
            confidence=result.get("confidence"),
            features=result.get("features"),
        )
        session.add(pred)
        session.commit()

        # Publish to Redis so WebSocket clients update immediately
        payload = json.dumps({"symbol": symbol, "direction": result.get("direction"), "confidence": result.get("confidence")})
        _redis.publish(f"predictions:{symbol}", payload)
        session.close()
    except Exception as exc:
        logger.error("Prediction failed for %s: %s", symbol, exc)
        raise self.retry(exc=exc, countdown=120)

"""
Backfill historical OHLCV data from yfinance into the database.

Usage:
    python scripts/backfill_history.py --symbols AAPL MSFT --period 2y --interval 1d
    python scripts/backfill_history.py --interval 1h --period 60d
"""
import argparse
import logging
import os
import sys
from datetime import timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import yfinance as yf
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.stock import StockCandle
from app.db.base import Base

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

DEFAULT_SYMBOLS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META",
    "JPM", "V", "NFLX", "AMD", "INTC", "QCOM", "BAC", "KO",
]


def backfill(symbols: list[str], period: str, interval: str):
    engine = create_engine(settings.sync_database_url)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    logger.info("Backfilling %d symbols | period=%s interval=%s", len(symbols), period, interval)

    data = yf.download(
        tickers=symbols,
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=True,
        group_by="ticker",
    )

    total = 0
    for symbol in symbols:
        try:
            df = data[symbol] if len(symbols) > 1 else data
            df = df.dropna(subset=["Close"])
            for ts, row in df.iterrows():
                candle = StockCandle(
                    time=ts.to_pydatetime().replace(tzinfo=timezone.utc),
                    symbol=symbol,
                    interval=interval,
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=int(row["Volume"]),
                )
                session.merge(candle)
            session.commit()
            total += len(df)
            logger.info("  %s: %d rows", symbol, len(df))
        except Exception as e:
            session.rollback()
            logger.warning("  Failed %s: %s", symbol, e)

    session.close()
    logger.info("Done. Total rows inserted/merged: %d", total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backfill OHLCV history from yfinance")
    parser.add_argument("--symbols", nargs="+", default=DEFAULT_SYMBOLS)
    parser.add_argument("--period", default="2y", help="yfinance period (e.g. 2y, 1y, 60d)")
    parser.add_argument("--interval", default="1d", help="Candle interval (1d, 1h, 5m, etc.)")
    args = parser.parse_args()
    backfill(args.symbols, args.period, args.interval)

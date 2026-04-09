"""Compute technical indicators from stored OHLCV candles using pandas-ta."""
import logging
from datetime import datetime, timedelta, timezone

import pandas as pd
import pandas_ta as ta

from workers.celery_app import app

logger = logging.getLogger(__name__)

INTERVALS = ["1d", "1h"]


@app.task(name="workers.tasks.indicators.compute_all_indicators")
def compute_all_indicators():
    from workers.tasks.ingestion import DEFAULT_SYMBOLS
    for symbol in DEFAULT_SYMBOLS:
        for interval in INTERVALS:
            compute_indicators_for_symbol.delay(symbol, interval)


@app.task(name="workers.tasks.indicators.compute_indicators_for_symbol", bind=True, max_retries=2)
def compute_indicators_for_symbol(self, symbol: str, interval: str):
    from workers.tasks.ingestion import _get_db_sync
    from app.models.stock import StockCandle, StockIndicator

    session = _get_db_sync()
    try:
        since = datetime.now(timezone.utc) - timedelta(days=200)
        rows = (
            session.query(StockCandle)
            .filter(StockCandle.symbol == symbol, StockCandle.interval == interval, StockCandle.time >= since)
            .order_by(StockCandle.time.asc())
            .all()
        )
        if len(rows) < 26:
            logger.debug("Not enough candles for %s/%s (%d rows)", symbol, interval, len(rows))
            return

        df = pd.DataFrame([
            {"time": r.time, "open": r.open, "high": r.high, "low": r.low, "close": r.close, "volume": r.volume}
            for r in rows
        ]).set_index("time")

        df.ta.sma(length=20, append=True)
        df.ta.sma(length=50, append=True)
        df.ta.ema(length=12, append=True)
        df.ta.ema(length=26, append=True)
        df.ta.rsi(length=14, append=True)
        df.ta.macd(fast=12, slow=26, signal=9, append=True)
        df.ta.bbands(length=20, append=True)
        df.ta.atr(length=14, append=True)

        df = df.dropna(subset=["SMA_20"])

        for ts, row in df.iterrows():
            indicator = StockIndicator(
                time=ts,
                symbol=symbol,
                interval=interval,
                sma_20=_safe(row, "SMA_20"),
                sma_50=_safe(row, "SMA_50"),
                ema_12=_safe(row, "EMA_12"),
                ema_26=_safe(row, "EMA_26"),
                rsi_14=_safe(row, "RSI_14"),
                macd=_safe(row, "MACD_12_26_9"),
                macd_signal=_safe(row, "MACDs_12_26_9"),
                macd_hist=_safe(row, "MACDh_12_26_9"),
                bb_upper=_safe(row, "BBU_20_2.0"),
                bb_mid=_safe(row, "BBM_20_2.0"),
                bb_lower=_safe(row, "BBL_20_2.0"),
                atr_14=_safe(row, "ATRr_14"),
            )
            session.merge(indicator)

        session.commit()
        logger.info("Computed indicators for %s/%s (%d rows)", symbol, interval, len(df))
    except Exception as exc:
        session.rollback()
        logger.error("Indicator computation failed for %s/%s: %s", symbol, interval, exc)
        raise self.retry(exc=exc, countdown=60)
    finally:
        session.close()


def _safe(row: pd.Series, col: str) -> float | None:
    val = row.get(col)
    if val is None or pd.isna(val):
        return None
    return float(val)

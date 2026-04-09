from datetime import datetime

from sqlalchemy import String, DateTime, Numeric, BigInteger, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class StockCandle(Base):
    """OHLCV candle data — backed by a TimescaleDB hypertable on `time`."""
    __tablename__ = "stock_candles"
    __table_args__ = (
        Index("ix_stock_candles_symbol_time", "symbol", "time"),
    )

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(20), primary_key=True)
    interval: Mapped[str] = mapped_column(String(10), primary_key=True)  # '1m','5m','1h','1d'
    open: Mapped[float | None] = mapped_column(Numeric(14, 4))
    high: Mapped[float | None] = mapped_column(Numeric(14, 4))
    low: Mapped[float | None] = mapped_column(Numeric(14, 4))
    close: Mapped[float | None] = mapped_column(Numeric(14, 4))
    volume: Mapped[int | None] = mapped_column(BigInteger)


class StockIndicator(Base):
    """Precomputed technical indicators per candle."""
    __tablename__ = "stock_indicators"
    __table_args__ = (
        Index("ix_stock_indicators_symbol_interval_time", "symbol", "interval", "time"),
    )

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(20), primary_key=True)
    interval: Mapped[str] = mapped_column(String(10), primary_key=True)

    sma_20: Mapped[float | None] = mapped_column(Numeric(14, 4))
    sma_50: Mapped[float | None] = mapped_column(Numeric(14, 4))
    ema_12: Mapped[float | None] = mapped_column(Numeric(14, 4))
    ema_26: Mapped[float | None] = mapped_column(Numeric(14, 4))
    rsi_14: Mapped[float | None] = mapped_column(Numeric(8, 4))
    macd: Mapped[float | None] = mapped_column(Numeric(14, 4))
    macd_signal: Mapped[float | None] = mapped_column(Numeric(14, 4))
    macd_hist: Mapped[float | None] = mapped_column(Numeric(14, 4))
    bb_upper: Mapped[float | None] = mapped_column(Numeric(14, 4))
    bb_mid: Mapped[float | None] = mapped_column(Numeric(14, 4))
    bb_lower: Mapped[float | None] = mapped_column(Numeric(14, 4))
    atr_14: Mapped[float | None] = mapped_column(Numeric(14, 4))

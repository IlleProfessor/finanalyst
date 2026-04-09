from datetime import datetime
from pydantic import BaseModel


class CandleOut(BaseModel):
    time: datetime
    symbol: str
    interval: str
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    volume: int | None

    model_config = {"from_attributes": True}


class IndicatorOut(BaseModel):
    time: datetime
    symbol: str
    interval: str
    sma_20: float | None
    sma_50: float | None
    ema_12: float | None
    ema_26: float | None
    rsi_14: float | None
    macd: float | None
    macd_signal: float | None
    macd_hist: float | None
    bb_upper: float | None
    bb_mid: float | None
    bb_lower: float | None
    atr_14: float | None

    model_config = {"from_attributes": True}


class QuoteOut(BaseModel):
    symbol: str
    price: float
    change: float
    change_pct: float
    volume: int | None
    timestamp: datetime

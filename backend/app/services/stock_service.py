"""Live quote fetching via yfinance (no API key required)."""
from datetime import datetime, timezone

import yfinance as yf

from app.schemas.stock import QuoteOut


async def get_live_quote(symbol: str) -> QuoteOut:
    ticker = yf.Ticker(symbol)
    info = ticker.fast_info

    price = float(info.last_price or 0)
    prev_close = float(info.previous_close or price)
    change = price - prev_close
    change_pct = (change / prev_close * 100) if prev_close else 0.0

    return QuoteOut(
        symbol=symbol,
        price=price,
        change=round(change, 4),
        change_pct=round(change_pct, 4),
        volume=int(info.three_month_average_volume or 0),
        timestamp=datetime.now(timezone.utc),
    )

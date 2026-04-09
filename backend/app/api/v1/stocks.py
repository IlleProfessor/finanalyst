from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.db.session import get_db
from app.models.stock import StockCandle, StockIndicator
from app.schemas.stock import CandleOut, IndicatorOut, QuoteOut
from app.services.stock_service import get_live_quote
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/{symbol}/candles", response_model=list[CandleOut])
async def get_candles(
    symbol: str,
    interval: str = Query("1d", description="Candle interval: 1m,5m,15m,1h,1d"),
    days: int = Query(90, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    result = await db.execute(
        select(StockCandle)
        .where(and_(StockCandle.symbol == symbol.upper(), StockCandle.interval == interval, StockCandle.time >= since))
        .order_by(StockCandle.time.asc())
    )
    return result.scalars().all()


@router.get("/{symbol}/indicators", response_model=list[IndicatorOut])
async def get_indicators(
    symbol: str,
    interval: str = Query("1d"),
    days: int = Query(90, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    result = await db.execute(
        select(StockIndicator)
        .where(and_(StockIndicator.symbol == symbol.upper(), StockIndicator.interval == interval, StockIndicator.time >= since))
        .order_by(StockIndicator.time.asc())
    )
    return result.scalars().all()


@router.get("/{symbol}/quote", response_model=QuoteOut)
async def get_quote(
    symbol: str,
    _: User = Depends(get_current_user),
):
    return await get_live_quote(symbol.upper())

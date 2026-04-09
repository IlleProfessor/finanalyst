from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.db.session import get_db
from app.models.news import NewsArticle, SymbolSentiment
from app.schemas.news import ArticleOut, SentimentSummaryOut
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=list[ArticleOut])
async def list_news(
    symbol: str | None = Query(None, description="Filter by symbol, e.g. AAPL"),
    hours: int = Query(24, ge=1, le=168),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    query = select(NewsArticle).where(NewsArticle.published_at >= since)
    if symbol:
        query = query.where(NewsArticle.related_symbols.any(symbol.upper()))  # type: ignore[arg-type]
    query = query.order_by(NewsArticle.published_at.desc()).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/sentiment/{symbol}", response_model=SentimentSummaryOut)
async def get_sentiment(
    symbol: str,
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    result = await db.execute(
        select(
            func.avg(NewsArticle.sentiment_score).label("sentiment_avg"),
            func.count().label("article_count"),
            func.sum((NewsArticle.sentiment_label == "positive").cast(type_=None)).label("positive_count"),
            func.sum((NewsArticle.sentiment_label == "negative").cast(type_=None)).label("negative_count"),
            func.sum((NewsArticle.sentiment_label == "neutral").cast(type_=None)).label("neutral_count"),
        ).where(
            and_(
                NewsArticle.published_at >= since,
                NewsArticle.related_symbols.any(symbol.upper()),  # type: ignore[arg-type]
            )
        )
    )
    row = result.one()
    return SentimentSummaryOut(
        symbol=symbol.upper(),
        sentiment_avg=float(row.sentiment_avg) if row.sentiment_avg else None,
        article_count=row.article_count or 0,
        positive_count=row.positive_count or 0,
        negative_count=row.negative_count or 0,
        neutral_count=row.neutral_count or 0,
    )

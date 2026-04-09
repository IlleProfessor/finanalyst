import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, Numeric, Integer, Text, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, ARRAY

from app.db.base import Base


class NewsArticle(Base):
    __tablename__ = "news_articles"
    __table_args__ = (
        Index("ix_news_articles_published_at", "published_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=False)
    headline: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    sentiment_label: Mapped[str | None] = mapped_column(String(10))   # positive/negative/neutral
    sentiment_score: Mapped[float | None] = mapped_column(Numeric(6, 4))
    related_symbols: Mapped[list[str] | None] = mapped_column(ARRAY(String))


class SymbolSentiment(Base):
    """Hourly aggregated sentiment per symbol."""
    __tablename__ = "symbol_sentiment"
    __table_args__ = (
        Index("ix_symbol_sentiment_symbol_time", "symbol", "time"),
    )

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(20), primary_key=True)
    sentiment_avg: Mapped[float | None] = mapped_column(Numeric(6, 4))
    article_count: Mapped[int | None] = mapped_column(Integer)
    positive_count: Mapped[int | None] = mapped_column(Integer)
    negative_count: Mapped[int | None] = mapped_column(Integer)
    neutral_count: Mapped[int | None] = mapped_column(Integer)

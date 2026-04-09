import uuid
from datetime import datetime
from pydantic import BaseModel


class ArticleOut(BaseModel):
    id: uuid.UUID
    published_at: datetime
    source: str
    headline: str
    summary: str | None
    url: str
    sentiment_label: str | None
    sentiment_score: float | None
    related_symbols: list[str] | None

    model_config = {"from_attributes": True}


class SentimentSummaryOut(BaseModel):
    symbol: str
    sentiment_avg: float | None
    article_count: int
    positive_count: int
    negative_count: int
    neutral_count: int

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, Numeric, Text, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.db.base import Base


class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (
        Index("ix_predictions_symbol_created_at", "symbol", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    interval: Mapped[str] = mapped_column(String(10), nullable=False)
    horizon: Mapped[str] = mapped_column(String(10), nullable=False)      # '1d','1w'
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    predicted_price: Mapped[float | None] = mapped_column(Numeric(14, 4))
    predicted_direction: Mapped[str | None] = mapped_column(String(10))   # up/down/neutral
    confidence: Mapped[float | None] = mapped_column(Numeric(6, 4))
    features: Mapped[dict | None] = mapped_column(JSONB)

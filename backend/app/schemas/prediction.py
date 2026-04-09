import uuid
from datetime import datetime
from pydantic import BaseModel


class PredictionOut(BaseModel):
    id: uuid.UUID
    created_at: datetime
    symbol: str
    interval: str
    horizon: str
    model_version: str
    predicted_price: float | None
    predicted_direction: str | None
    confidence: float | None

    model_config = {"from_attributes": True}

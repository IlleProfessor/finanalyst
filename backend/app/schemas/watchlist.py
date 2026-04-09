import uuid
from datetime import datetime
from pydantic import BaseModel


class WatchlistCreate(BaseModel):
    name: str


class WatchlistSymbolAdd(BaseModel):
    symbol: str


class WatchlistSymbolOut(BaseModel):
    symbol: str
    added_at: datetime

    model_config = {"from_attributes": True}


class WatchlistOut(BaseModel):
    id: uuid.UUID
    name: str
    created_at: datetime
    symbols: list[WatchlistSymbolOut] = []

    model_config = {"from_attributes": True}

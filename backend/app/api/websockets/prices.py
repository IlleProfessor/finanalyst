"""
WebSocket endpoint for real-time price streaming.

Flow: yfinance polling → Redis PUBLISH "prices:{symbol}" → this handler → browser.
When Alpaca is added later, only the publisher (ingestion worker) changes.
"""
import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import redis.asyncio as aioredis

from app.core.config import settings

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        # symbol → set of active WebSocket connections
        self._subs: dict[str, set[WebSocket]] = {}

    async def subscribe(self, symbol: str, ws: WebSocket):
        self._subs.setdefault(symbol, set()).add(ws)

    async def unsubscribe(self, symbol: str, ws: WebSocket):
        self._subs.get(symbol, set()).discard(ws)

    async def broadcast(self, symbol: str, message: str):
        dead = set()
        for ws in self._subs.get(symbol, set()):
            try:
                await ws.send_text(message)
            except Exception:
                dead.add(ws)
        self._subs[symbol] -= dead


manager = ConnectionManager()


async def _redis_listener():
    """Background task: subscribe to all price channels and fan out to WS clients."""
    r = aioredis.from_url(settings.redis_url, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.psubscribe("prices:*")

    async for message in pubsub.listen():
        if message["type"] != "pmessage":
            continue
        channel: str = message["channel"]  # e.g. "prices:AAPL"
        symbol = channel.split(":", 1)[1]
        await manager.broadcast(symbol, message["data"])


@router.on_event("startup")
async def start_redis_listener():  # type: ignore[misc]
    asyncio.create_task(_redis_listener())


@router.websocket("/prices/{symbol}")
async def price_ws(symbol: str, ws: WebSocket):
    await ws.accept()
    sym = symbol.upper()
    await manager.subscribe(sym, ws)
    try:
        while True:
            # Keep the connection alive; client can send pings
            await ws.receive_text()
    except WebSocketDisconnect:
        await manager.unsubscribe(sym, ws)

"""News aggregation helpers — called by Celery workers, also usable directly."""
import hashlib
import re
from datetime import datetime, timezone
from typing import Any

import httpx
import feedparser

from app.core.config import settings

# Symbols we attempt to link articles to from their text
_COMMON_SYMBOLS = re.compile(
    r'\b(AAPL|MSFT|GOOGL|GOOG|AMZN|NVDA|META|TSLA|BRK\.?[AB]|JPM|V|MA|UNH|JNJ|WMT|XOM|CVX|'
    r'BAC|PG|HD|KO|PFE|ABBV|AVGO|LLY|MRK|PEP|COST|TMO|ACN|CSCO|ABT|MCD|NKE|'
    r'AMD|INTC|QCOM|TXN|CRM|ORCL|ADBE|NFLX|PYPL|SQ|SHOP|COIN|PLTR)\b'
)


def _url_hash(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()[:64]


def extract_symbols(text: str) -> list[str]:
    return list(set(_COMMON_SYMBOLS.findall(text)))


async def fetch_newsapi(query: str = "stock market", page_size: int = 20) -> list[dict[str, Any]]:
    if not settings.news_api_key:
        return []
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "apiKey": settings.news_api_key,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
    articles = resp.json().get("articles", [])
    return [
        {
            "url_hash": _url_hash(a["url"]),
            "published_at": datetime.fromisoformat(a["publishedAt"].replace("Z", "+00:00")),
            "source": a.get("source", {}).get("name", "NewsAPI"),
            "headline": a.get("title", ""),
            "summary": a.get("description"),
            "url": a["url"],
            "related_symbols": extract_symbols(f"{a.get('title','')} {a.get('description','')}"),
        }
        for a in articles
        if a.get("url") and a.get("title")
    ]


async def fetch_rss(feed_url: str, source_name: str) -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(feed_url)
        resp.raise_for_status()
    feed = feedparser.parse(resp.text)
    results = []
    for entry in feed.entries[:30]:
        url = entry.get("link", "")
        if not url:
            continue
        published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc) if entry.get("published_parsed") else datetime.now(timezone.utc)
        text = f"{entry.get('title','')} {entry.get('summary','')}"
        results.append({
            "url_hash": _url_hash(url),
            "published_at": published_at,
            "source": source_name,
            "headline": entry.get("title", ""),
            "summary": entry.get("summary"),
            "url": url,
            "related_symbols": extract_symbols(text),
        })
    return results

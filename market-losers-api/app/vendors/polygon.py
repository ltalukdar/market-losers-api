from __future__ import annotations
import httpx
from typing import Dict, Any, Iterable, List, Tuple

BASE = "https://api.polygon.io"

async def polygon_get(path: str, params: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as cx:
        r = await cx.get(f"{BASE}{path}", params={**params, "apiKey": api_key})
        r.raise_for_status()
        return r.json()

async def full_market_snapshot(api_key: str) -> Dict[str, Any]:
    # Returns up to ~10k symbols snapshot; paginate if needed (Polygon may return all in one)
    return await polygon_get("/v2/snapshot/locale/us/markets/stocks/tickers", {}, api_key)

async def iter_nasdaq_tickers(api_key: str) -> Iterable[Dict[str, Any]]:
    # Iterate all NASDAQ-listed tickers via /v3/reference/tickers with exchange XNAS
    cursor = None
    params = {"market": "stocks", "active": "true", "limit": 1000, "exchange": "XNAS"}
    while True:
        data = await polygon_get("/v3/reference/tickers", {**params, **({"cursor": cursor} if cursor else {})}, api_key)
        for t in data.get("results", []) or []:
            yield t
        cursor = data.get("next_url", None)
        if not cursor:
            break

async def fetch_news(api_key: str, ticker: str, limit: int = 5) -> List[Dict[str, Any]]:
    data = await polygon_get("/v2/reference/news", {"ticker": ticker, "limit": limit}, api_key)
    return data.get("results", []) or []

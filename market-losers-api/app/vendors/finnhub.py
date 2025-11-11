from __future__ import annotations
import httpx
from typing import Dict, Any, List

BASE = "https://finnhub.io/api/v1"

async def finnhub_get(path: str, params: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as cx:
        r = await cx.get(f"{BASE}{path}", params={**params, "token": api_key})
        r.raise_for_status()
        return r.json()

async def sp500_constituents(api_key: str) -> List[str]:
    # S&P 500 members: ^GSPC
    data = await finnhub_get("/index/constituents", {"symbol": "^GSPC"}, api_key)
    return data.get("constituents", []) or []

async def upgrades_downgrades(api_key: str, symbol: str, _from: str, _to: str) -> List[Dict[str, Any]]:
    data = await finnhub_get("/stock/upgrade-downgrade", {"symbol": symbol, "from": _from, "to": _to}, api_key)
    return data or []

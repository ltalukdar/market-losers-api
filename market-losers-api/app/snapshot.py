from __future__ import annotations
from typing import Dict, Any
from .config import settings
from .vendors.polygon import full_market_snapshot
import asyncio, time

class SnapshotStore:
    def __init__(self):
        self.data: Dict[str, Dict[str, float]] = {}
        self.last_refreshed: float = 0.0
        self._lock = asyncio.Lock()

    async def refresh_loop(self):
        while True:
            try:
                await self.refresh_once()
            except Exception:
                pass
            await asyncio.sleep(settings.refresh_seconds)

    async def refresh_once(self):
        if not settings.polygon_key:
            return
        snap = await full_market_snapshot(settings.polygon_key)
        tickers = snap.get("tickers", []) or []
        data = {}
        for t in tickers:
            tk = t.get("ticker")
            if not tk:
                continue
            last = (t.get("lastTrade") or {}).get("p")
            prev = (t.get("prevDay") or {}).get("c")
            vol  = (t.get("day") or {}).get("v") or 0
            if last is None or prev is None:
                continue
            data[tk] = {"last": float(last), "prev": float(prev), "vol": float(vol)}
        async with self._lock:
            self.data = data
            self.last_refreshed = time.time()

    async def get(self) -> Dict[str, Dict[str, float]]:
        async with self._lock:
            return dict(self.data)

SNAPSHOT = SnapshotStore()

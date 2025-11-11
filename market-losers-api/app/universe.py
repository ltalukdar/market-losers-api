from __future__ import annotations
from typing import Set, Dict, Any
from .config import settings
from .vendors.finnhub import sp500_constituents
from .vendors.polygon import iter_nasdaq_tickers
import asyncio

class UniverseStore:
    def __init__(self):
        self.sp500: Set[str] = set()
        self.nasdaq_all: Set[str] = set()
        self.nasdaq_biotech: Set[str] = set()

    async def refresh(self) -> None:
        # Load S&P 500
        if settings.finnhub_key:
            try:
                self.sp500 = set(await sp500_constituents(settings.finnhub_key))
            except Exception:
                # keep old if fails
                pass

        # Load NASDAQ all and biotech via Polygon metadata
        if settings.polygon_key:
            try:
                nas_all = set()
                biotech = set()
                async for t in iter_nasdaq_tickers(settings.polygon_key):
                    ticker = t.get("ticker")
                    if not ticker:
                        continue
                    nas_all.add(ticker)
                    desc = (t.get("sic_description") or t.get("description") or "").lower()
                    # crude, but effective for bootstrap
                    if any(k in desc for k in settings.biotech_sic_keywords):
                        biotech.add(ticker)
                if nas_all:
                    self.nasdaq_all = nas_all
                if biotech:
                    self.nasdaq_biotech = biotech
            except Exception:
                pass

UNIVERSE = UniverseStore()

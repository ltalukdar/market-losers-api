from __future__ import annotations
from fastapi import FastAPI, Query
from typing import List, Dict, Any
import asyncio, time
from .config import settings
from .snapshot import SNAPSHOT
from .universe import UNIVERSE
from .logic import rank_bottom_n
from .explain import explain_move
from .schemas import LoserRow, LoserList

app = FastAPI(title="Market Losers API", version="1.0.0")

@app.on_event("startup")
async def _startup():
    # prime universes and snapshots, then start background loops
    await UNIVERSE.refresh()
    await SNAPSHOT.refresh_once()
    asyncio.create_task(SNAPSHOT.refresh_loop())
    # refresh universe once per day
    async def universe_loop():
        while True:
            try:
                await UNIVERSE.refresh()
            except Exception:
                pass
            await asyncio.sleep(24*3600)
    asyncio.create_task(universe_loop())

@app.get("/health")
async def health():
    return {"ok": True, "last_snapshot": SNAPSHOT.last_refreshed}

async def _serve_universe(universe: List[str], limit: int) -> LoserList:
    snap = await SNAPSHOT.get()
    ranked = rank_bottom_n(universe, snap, n=limit)
    rows: List[LoserRow] = []
    for (tk, pct, last, vol) in ranked:
        reason, cites = await explain_move(tk)
        rows.append(LoserRow(
            ticker=tk, pct_change=round(pct, 2), price=round(last, 2), volume=int(vol),
            reason=reason, citations=cites
        ))
    return LoserList(
        data=rows,
        universe_size=len(universe),
        last_snapshot_epoch=SNAPSHOT.last_refreshed
    )

@app.get("/losers/sp500", response_model=LoserList)
async def losers_sp500(limit: int = Query(10, ge=1, le=25)):
    universe = list(UNIVERSE.sp500)
    return await _serve_universe(universe, limit=limit)

@app.get("/losers/nasdaq", response_model=LoserList)
async def losers_nasdaq(limit: int = Query(10, ge=1, le=25), composite: bool = Query(True)):
    # composite=True means "all NASDAQ-listed symbols"; for speed, user can set composite=False and supply their own list
    universe = list(UNIVERSE.nasdaq_all)
    return await _serve_universe(universe, limit=limit)

@app.get("/losers/nasdaq_biotech", response_model=LoserList)
async def losers_nasdaq_biotech(limit: int = Query(10, ge=1, le=25)):
    universe = list(UNIVERSE.nasdaq_biotech)
    return await _serve_universe(universe, limit=limit)

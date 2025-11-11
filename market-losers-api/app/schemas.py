from __future__ import annotations
from typing import List, Dict
from pydantic import BaseModel, Field

class LoserRow(BaseModel):
    ticker: str
    pct_change: float = Field(..., description="Percent change vs previous close")
    price: float
    volume: int
    reason: str
    citations: List[Dict[str, str]]

class LoserList(BaseModel):
    data: List[LoserRow]
    universe_size: int
    last_snapshot_epoch: float

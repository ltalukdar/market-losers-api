from __future__ import annotations
from typing import Iterable, List, Dict, Any, Tuple
from .config import settings

def rank_bottom_n(universe: Iterable[str], snapshot: Dict[str, Dict[str, float]], n: int = 10) -> List[Tuple[str, float, float, float]]:
    rows: List[Tuple[str, float, float, float]] = []
    for tk in universe:
        s = snapshot.get(tk)
        if not s:
            continue
        last, prev, vol = s.get("last"), s.get("prev"), s.get("vol", 0)
        if not last or not prev or prev <= 0:
            continue
        if vol < settings.min_volume or last < settings.min_price:
            continue
        pct = (last - prev) / prev * 100.0
        rows.append((tk, pct, last, vol))
    rows.sort(key=lambda r: r[1])  # ascending by % change
    return rows[:n]

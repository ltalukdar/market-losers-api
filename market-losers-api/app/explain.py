from __future__ import annotations
from typing import Tuple, List, Dict, Any
from datetime import datetime, timedelta, timezone
from .config import settings
from .vendors.polygon import fetch_news
from .vendors.finnhub import upgrades_downgrades

def _pick_best_news(articles: List[Dict[str, Any]]) -> Dict[str, Any] | None:
    if not articles:
        return None
    # Prefer most recent with title length signal
    articles = sorted(articles, key=lambda a: a.get("published_utc",""), reverse=True)
    return articles[0]

async def explain_move(ticker: str) -> Tuple[str, List[Dict[str, str]]]:
    cites: List[Dict[str, str]] = []
    reason = None

    # News
    try:
        news = await fetch_news(settings.polygon_key, ticker, limit=5) if settings.polygon_key else []
    except Exception:
        news = []

    n0 = _pick_best_news(news)
    if n0:
        title = n0.get("title") or n0.get("description") or "News"
        url = n0.get("article_url") or n0.get("url") or ""
        reason = title
        if url:
            cites.append({"title": n0.get("publisher",{}).get("name","news"), "url": url})

    # Analyst actions (last N days)
    try:
        to = datetime.now(timezone.utc).date()
        frm = to - timedelta(days=settings.ratings_lookback_days)
        ratings = await upgrades_downgrades(settings.finnhub_key, ticker, frm.isoformat(), to.isoformat()) if settings.finnhub_key else []
    except Exception:
        ratings = []

    if ratings:
        # Add the freshest rating change to citations
        r0 = sorted(ratings, key=lambda r: r.get("gradeTime",0), reverse=True)[0]
        txt = f"{r0.get('fromGrade','?')}→{r0.get('toGrade','?')} by {r0.get('company','analyst')}"
        cites.append({"title": txt, "url": "https://finnhub.io"})
        if not reason:
            reason = txt

    if not reason:
        reason = "No fresh news or analyst actions in the last few days."

    return reason, cites

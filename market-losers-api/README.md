# Market Losers API

A minimal FastAPI service that returns, in near real-time, the **top 10 worst performers** for:
- S&P 500
- All NASDAQ-listed stocks (proxy for Nasdaq Composite)
- NASDAQ Biotech (via Polygon SIC description heuristics: contains any of `biotech|biological|pharmaceut`)

Each row includes a one-line reason and **citations** (news + recent analyst rating actions).

> **Note:** Real-time data requires vendor API keys and paid plans. Free tiers may be delayed.

## Quickstart (Local)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export POLYGON_KEY=YOUR_KEY
export FINNHUB_KEY=YOUR_KEY
uvicorn app.main:app --reload --port 8000
```

Open: http://localhost:8000/docs

## Environment variables

- `POLYGON_KEY` (required for snapshots + news + NASDAQ ticker metadata)
- `FINNHUB_KEY` (required for S&P 500 constituents + analyst actions)
- `REFRESH_SECONDS` (default 45)
- `RATINGS_LOOKBACK_DAYS` (default 3)
- `MIN_VOLUME` (default 200000)
- `MIN_PRICE` (default $1)
- `BIOTECH_SIC_KEYWORDS` (default `biotech|biological|pharmaceut`)

## API

- `GET /losers/sp500?limit=10`
- `GET /losers/nasdaq?limit=10`
- `GET /losers/nasdaq_biotech?limit=10`

Each returns:
```json
{
  "data": [{"ticker":"ABCD","pct_change":-12.4,"price":17.23,"volume":3200000,"reason":"...","citations":[{"title":"Reuters","url":"..."}]}],
  "universe_size": 503,
  "last_snapshot_epoch": 1731300000.0
}
```

## Deploy to Render

1. Create a new **Web Service** → **Blueprint** using this repo or **Docker** using `Dockerfile`.
2. Set env vars `POLYGON_KEY`, `FINNHUB_KEY`.
3. Health check path: `/health`.
4. After deploy, copy the base URL (e.g., `https://market-losers-api.onrender.com`).

## (Optional) Deploy to Vercel

Python on Vercel runs as serverless functions. This repo includes `api/index.py` that imports the FastAPI app.
If you deploy here, add `mangum` to `requirements.txt` and ensure Vercel picks up the function.
> Render or Fly.io with the provided Dockerfile is simpler for long-running background refresh loops.

## Hook up as a **Custom GPT Action**

1. Open ChatGPT → **Create a GPT** → **Actions** → **Add Action**.
2. Upload `openapi.yaml` and replace the `servers.url` with your deployed URL.
3. In the **Instructions** for the GPT, tell it:
   > When asked for worst performers, call `/losers/sp500`, `/losers/nasdaq`, or `/losers/nasdaq_biotech`. Render a table with Ticker, % Change, Price, Volume, Reason. Append citations as clickable links.

## Notes & Improvements

- The NASDAQ biotech list is inferred from Polygon `sic_description` (keywords). For higher fidelity, augment with Finnhub `profile2` across tickers and cache daily.
- We use Polygon **full-market snapshot** to avoid per-ticker price calls.
- If no fresh news/ratings, we return a neutral fallback message.
- Consider adding sector/ETF context and circuit-breaker or halt flags.
- Add Redis for shared caching across workers if you scale horizontally.

## License
MIT

from pydantic import BaseModel
import os

class Settings(BaseModel):
    polygon_key: str = os.getenv("POLYGON_KEY", "")
    finnhub_key: str = os.getenv("FINNHUB_KEY", "")
    refresh_seconds: int = int(os.getenv("REFRESH_SECONDS", "45"))
    ratings_lookback_days: int = int(os.getenv("RATINGS_LOOKBACK_DAYS", "3"))
    min_volume: int = int(os.getenv("MIN_VOLUME", "200000"))
    min_price: float = float(os.getenv("MIN_PRICE", "1"))
    biotech_sic_keywords: tuple[str, ...] = tuple(
        os.getenv("BIOTECH_SIC_KEYWORDS", "biotech|biological|pharmaceut").split("|")
    )

settings = Settings()

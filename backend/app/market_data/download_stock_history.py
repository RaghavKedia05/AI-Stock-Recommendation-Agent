from dataclasses import dataclass, field
from datetime import UTC, datetime

import pandas as pd
import yfinance as yf

from app.core.api_error_handlers import ApplicationError
from app.core.application_settings import get_application_settings
from app.market_data.normalize_ticker_symbol import normalize_ticker_symbol
from app.market_data.stock_data_cache import StockDataCache

ALLOWED_PERIODS = {"6mo", "1y", "2y", "5y", "max"}
STANDARD_COLUMNS = ["Open", "High", "Low", "Close", "Adjusted Close", "Volume"]


@dataclass
class StockHistory:
    ticker: str
    frame: pd.DataFrame
    company_name: str | None = None
    exchange: str | None = None
    currency: str | None = None
    fetched_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    from_cache: bool = False


def clean_stock_history(raw_frame: pd.DataFrame) -> pd.DataFrame:
    if raw_frame.empty:
        raise ApplicationError("No market data was returned for this ticker.", "ticker_not_found", 404)
    frame = raw_frame.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame.index = pd.to_datetime(frame.index, utc=True).tz_convert(None).normalize()
    frame.index.name = "Date"
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    frame = frame.rename(columns={"Adj Close": "Adjusted Close"})
    if "Adjusted Close" not in frame and "Close" in frame:
        frame["Adjusted Close"] = frame["Close"]
    required = ["Open", "High", "Low", "Close", "Volume"]
    if any(column not in frame for column in required):
        raise ApplicationError("Market data is missing required OHLCV fields.", "invalid_market_data", 502)
    for column in STANDARD_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=["Open", "High", "Low", "Close", "Volume"])
    frame = frame[(frame[["Open", "High", "Low", "Close"]] > 0).all(axis=1)]
    if frame.empty:
        raise ApplicationError("No usable price observations remain after cleaning.", "insufficient_data", 422)
    return frame[STANDARD_COLUMNS]


def download_stock_history(ticker: str, period: str = "2y") -> StockHistory:
    symbol = normalize_ticker_symbol(ticker)
    if period not in ALLOWED_PERIODS:
        raise ApplicationError("Unsupported period.", "invalid_period", 422)
    settings = get_application_settings()
    cache = StockDataCache(settings.data_cache_directory, settings.market_data_cache_ttl_seconds)
    key = f"{symbol}:{period}"
    cached = cache.get(key)
    if cached is not None:
        frame, details = cached
        return StockHistory(symbol, frame, **details, from_cache=True)
    try:
        instrument = yf.Ticker(symbol)
        raw_frame = instrument.history(period=period, auto_adjust=False, timeout=settings.market_data_timeout_seconds)
        frame = clean_stock_history(raw_frame)
        info = instrument.get_info() or {}
    except ApplicationError:
        raise
    except Exception as error:
        raise ApplicationError("Market-data provider request failed.", "market_data_unavailable", 503) from error
    details = {
        "company_name": info.get("longName") or info.get("shortName"),
        "exchange": info.get("exchange"),
        "currency": info.get("currency"),
    }
    cache.set(key, frame, details)
    return StockHistory(symbol, frame, **details)

import pandas as pd
import pytest

from app.core.api_error_handlers import ApplicationError
from app.market_data.download_stock_history import clean_stock_history


def test_cleans_sorts_and_deduplicates_market_data() -> None:
    dates = pd.to_datetime(["2024-01-02", "2024-01-01", "2024-01-02"])
    raw = pd.DataFrame(
        {
            "Open": [11, 10, 12],
            "High": [12, 11, 13],
            "Low": [10, 9, 11],
            "Close": [11.5, 10.5, 12.5],
            "Adj Close": [11.5, 10.5, 12.5],
            "Volume": [100, 90, 110],
        },
        index=dates,
    )
    cleaned = clean_stock_history(raw)
    assert cleaned.index.is_monotonic_increasing
    assert len(cleaned) == 2
    assert cleaned.iloc[-1]["Close"] == 12.5


def test_rejects_empty_market_data() -> None:
    with pytest.raises(ApplicationError):
        clean_stock_history(pd.DataFrame())

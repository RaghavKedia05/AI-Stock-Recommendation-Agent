from unittest.mock import patch

from app.core.application_settings import get_application_settings
from app.market_data.download_stock_history import download_stock_history


def test_cached_history_keeps_company_details(deterministic_prices, tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(get_application_settings(), "data_cache_directory", tmp_path)
    with patch("app.market_data.download_stock_history.yf.Ticker") as ticker:
        ticker.return_value.history.return_value = deterministic_prices
        ticker.return_value.get_info.return_value = {"longName": "Test Inc.", "exchange": "NMS", "currency": "USD"}
        download_stock_history("TEST")
        cached = download_stock_history("TEST")
    assert cached.from_cache and ticker.call_count == 1
    assert (cached.company_name, cached.exchange, cached.currency) == ("Test Inc.", "NMS", "USD")

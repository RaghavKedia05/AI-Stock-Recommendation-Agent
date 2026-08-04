from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.market_data.download_stock_history import StockHistory


def test_health_endpoint() -> None:
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_invalid_history_period_returns_validation_error() -> None:
    response = TestClient(app).get("/api/stocks/AAPL/history?period=forever")
    assert response.status_code == 422


def test_overview_uses_downloaded_market_data(deterministic_prices) -> None:
    history = StockHistory("AAPL", deterministic_prices, "Apple", "NMS", "USD")
    with patch("app.api.stock_market_data_routes.download_stock_history", return_value=history):
        response = TestClient(app).get("/api/stocks/AAPL/overview")
    assert response.status_code == 200
    assert response.json()["company_name"] == "Apple"
    assert response.json()["latest_price"] == deterministic_prices["Close"].iloc[-1]

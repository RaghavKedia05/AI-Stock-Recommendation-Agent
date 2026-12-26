from dataclasses import replace
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.core.application_settings import get_application_settings
from app.machine_learning.backtest_signals import buy_and_hold, rule_based_signals, run_backtest
from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.main import app
from app.market_data.download_stock_history import StockHistory


def series(values) -> pd.Series:
    return pd.Series(values, index=pd.date_range("2024-01-01", periods=len(values), freq="D"))


def test_signal_is_traded_the_next_day_not_the_same_day() -> None:
    result = run_backtest(series([100.0, 110.0, 121.0]), series(["HOLD", "BUY", "BUY"]), cost_bps=0)
    assert result.total_return == pytest.approx(0.10)


def test_sell_gains_when_the_price_falls() -> None:
    result = run_backtest(series([100.0, 90.0]), series(["SELL", "SELL"]), cost_bps=0)
    assert result.total_return == pytest.approx(0.10)


def test_costs_are_charged_when_the_position_changes() -> None:
    result = run_backtest(series([100.0] * 4), series(["BUY", "SELL", "SELL", "SELL"]), cost_bps=100)
    assert result.total_return == pytest.approx(0.99 * 0.98 - 1)
    assert result.trades == 2


def test_all_hold_does_nothing() -> None:
    result = run_backtest(series([100.0, 120.0, 80.0]), series(["HOLD"] * 3), cost_bps=10)
    assert (result.total_return, result.max_drawdown, result.sharpe_ratio, result.trades) == (0, 0, 0, 0)


def test_drawdown_counts_a_fall_from_the_starting_value() -> None:
    assert buy_and_hold(series([100.0, 80.0, 90.0]), cost_bps=0).max_drawdown == pytest.approx(-0.20)


def test_rule_signals_never_use_future_prices(deterministic_prices) -> None:
    full = rule_based_signals(calculate_technical_indicators(deterministic_prices))
    partial = rule_based_signals(calculate_technical_indicators(deterministic_prices.iloc[:120]))
    pd.testing.assert_series_equal(full.iloc[:120], partial)
    assert set(full) <= {"BUY", "HOLD", "SELL"}


@pytest.fixture
def api_history(deterministic_prices, tmp_path, monkeypatch):
    monkeypatch.setattr(get_application_settings(), "model_directory", tmp_path)
    return StockHistory("TEST", deterministic_prices, "Test", "NMS", "USD")


BODY = {"ticker": "TEST", "prediction_horizon": 3, "buy_threshold": 0.005, "sell_threshold": -0.005}


def test_backtest_endpoint_reports_unseen_days_only(api_history) -> None:
    with patch("app.api.backtest_routes.download_stock_history", return_value=api_history):
        response = TestClient(app).post("/api/backtests/run", json={**BODY, "prediction_horizon": 1})
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body["strategies"]) == {"model", "rules", "buy_and_hold"}
    assert len(body["equity"]) == body["trading_days"] < len(api_history.frame) * 0.2
    assert np.isfinite([s["total_return"] for s in body["strategies"].values()]).all()


def test_backtest_endpoint_rejects_too_little_data(api_history) -> None:
    api_history = replace(api_history, frame=api_history.frame.iloc[:150])
    with patch("app.api.backtest_routes.download_stock_history", return_value=api_history):
        response = TestClient(app).post("/api/backtests/run", json=BODY)
    assert response.status_code == 422
    assert "longer period" in response.json()["error"]["message"]

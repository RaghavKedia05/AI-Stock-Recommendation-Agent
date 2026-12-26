"""Simulate following BUY, HOLD and SELL signals on days the model never trained on."""

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from app.core.api_error_handlers import ApplicationError
from app.machine_learning.calculate_technical_indicators import FEATURE_COLUMNS

TRADING_DAYS = 252
POSITIONS = {"BUY": 1.0, "HOLD": 0.0, "SELL": -1.0}


@dataclass(frozen=True)
class BacktestResult:
    equity: pd.Series
    total_return: float
    max_drawdown: float
    sharpe_ratio: float
    trades: int


def rule_based_signals(featured: pd.DataFrame) -> pd.Series:
    """Score trend (2), RSI (2), MACD (1) and price versus its 20-day average (1). Missing indicators are skipped."""
    close = featured["Close"]
    sma_200 = close.rolling(200).mean()
    rules = [
        (2, featured["SMA_50"].notna() & sma_200.notna(), np.where(featured["SMA_50"] > sma_200, 1, -1)),
        (
            2,
            featured["RSI_14"].notna(),
            np.select([featured["RSI_14"] < 30, featured["RSI_14"] > 70], [1, -1], default=0),
        ),
        (1, featured["MACD_Signal"].notna(), np.where(featured["MACD"] > featured["MACD_Signal"], 1, -1)),
        (1, featured["SMA_20"].notna(), np.where(close > featured["SMA_20"], 1, -1)),
    ]
    score = sum(np.where(ready, weight * direction, 0) for weight, ready, direction in rules)
    available = sum(np.where(ready, weight, 0) for weight, ready, _ in rules)
    normalized = np.divide(score, available, out=np.zeros(len(featured)), where=available > 0)
    return pd.Series(
        np.select([normalized >= 0.5, normalized <= -0.5], ["BUY", "SELL"], default="HOLD"), index=featured.index
    )


def run_backtest(close: pd.Series, signals: pd.Series, cost_bps: float) -> BacktestResult:
    """Hold +1, 0 or -1 from the day after each signal, and pay a cost whenever the position changes."""
    position = signals.map(POSITIONS).shift(1).fillna(0.0)
    turnover = position.diff().abs().fillna(position.abs())
    daily = position * close.pct_change().fillna(0.0) - turnover * cost_bps / 10_000
    return _summarize(daily, int(((turnover > 0) & (position != 0)).sum()))


def buy_and_hold(close: pd.Series, cost_bps: float) -> BacktestResult:
    daily = close.pct_change().fillna(0.0)
    daily.iloc[0] -= cost_bps / 10_000
    return _summarize(daily, 1)


def _summarize(daily: pd.Series, trades: int) -> BacktestResult:
    equity = (1 + daily).cumprod()
    peak = equity.cummax().clip(lower=1.0)
    deviation = float(daily.std())
    return BacktestResult(
        equity=equity,
        total_return=float(equity.iloc[-1] - 1),
        max_drawdown=float((equity / peak - 1).min()),
        sharpe_ratio=float(daily.mean() / deviation * np.sqrt(TRADING_DAYS)) if deviation > 0 else 0.0,
        trades=trades,
    )


def backtest_on_unseen_days(
    model: Any, metadata: dict[str, Any], featured: pd.DataFrame, cost_bps: float
) -> dict[str, BacktestResult]:
    """Compare the model, simple rules and buy-and-hold on the test period.

    The first `prediction_horizon` test days are skipped. Validation labels look that far ahead, so those
    days could have influenced which model was chosen.
    """
    rules = rule_based_signals(featured)
    complete = featured.dropna(subset=FEATURE_COLUMNS)
    unseen = complete.loc[pd.Timestamp(metadata["testing_period"][0]) :].iloc[metadata["prediction_horizon"] :]
    if len(unseen) < 20:
        raise ApplicationError("Choose a longer period to run a backtest.", "insufficient_data", 422)
    model_signals = pd.Series(model.predict(unseen[FEATURE_COLUMNS]), index=unseen.index)
    return {
        "model": run_backtest(unseen["Close"], model_signals, cost_bps),
        "rules": run_backtest(unseen["Close"], rules.loc[unseen.index], cost_bps),
        "buy_and_hold": buy_and_hold(unseen["Close"], cost_bps),
    }

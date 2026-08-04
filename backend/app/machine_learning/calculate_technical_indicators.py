from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class IndicatorWindows:
    short_sma: int = 5
    medium_sma: int = 20
    long_sma: int = 50
    fast_ema: int = 12
    slow_ema: int = 26
    rsi: int = 14
    volatility: int = 20
    momentum: int = 10


FEATURE_COLUMNS = [
    "Daily_Return",
    "Return_Lag_1",
    "Return_Lag_2",
    "Return_Lag_5",
    "SMA_5",
    "SMA_20",
    "SMA_50",
    "EMA_12",
    "EMA_26",
    "RSI_14",
    "MACD",
    "MACD_Signal",
    "Bollinger_Upper",
    "Bollinger_Lower",
    "Bollinger_Width",
    "Rolling_Volatility",
    "Price_Momentum",
    "Rate_Of_Change",
    "Volume_Pct_Change",
    "Volume_MA_20",
    "Price_To_SMA_20",
    "High_Low_Range",
    "Open_Close_Range",
]
DEFAULT_INDICATOR_WINDOWS = IndicatorWindows()


def calculate_technical_indicators(
    prices: pd.DataFrame, windows: IndicatorWindows = DEFAULT_INDICATOR_WINDOWS
) -> pd.DataFrame:
    frame = prices.copy().sort_index()
    close = frame["Close"].astype(float)
    volume = frame["Volume"].astype(float)
    frame["Daily_Return"] = close.pct_change()
    for lag in (1, 2, 5):
        frame[f"Return_Lag_{lag}"] = frame["Daily_Return"].shift(lag)
    frame["SMA_5"] = close.rolling(windows.short_sma).mean()
    frame["SMA_20"] = close.rolling(windows.medium_sma).mean()
    frame["SMA_50"] = close.rolling(windows.long_sma).mean()
    frame["EMA_12"] = close.ewm(span=windows.fast_ema, adjust=False).mean()
    frame["EMA_26"] = close.ewm(span=windows.slow_ema, adjust=False).mean()
    delta = close.diff()
    average_gain = delta.clip(lower=0).ewm(alpha=1 / windows.rsi, adjust=False, min_periods=windows.rsi).mean()
    average_loss = (-delta.clip(upper=0)).ewm(alpha=1 / windows.rsi, adjust=False, min_periods=windows.rsi).mean()
    relative_strength = average_gain / average_loss.replace(0, np.nan)
    frame["RSI_14"] = (100 - 100 / (1 + relative_strength)).fillna(100).where(average_gain.ne(0), 0)
    frame["MACD"] = frame["EMA_12"] - frame["EMA_26"]
    frame["MACD_Signal"] = frame["MACD"].ewm(span=9, adjust=False).mean()
    rolling_std = close.rolling(windows.medium_sma).std()
    frame["Bollinger_Upper"] = frame["SMA_20"] + 2 * rolling_std
    frame["Bollinger_Lower"] = frame["SMA_20"] - 2 * rolling_std
    frame["Bollinger_Width"] = (frame["Bollinger_Upper"] - frame["Bollinger_Lower"]) / frame["SMA_20"]
    frame["Rolling_Volatility"] = frame["Daily_Return"].rolling(windows.volatility).std() * np.sqrt(252)
    frame["Price_Momentum"] = close - close.shift(windows.momentum)
    frame["Rate_Of_Change"] = close.pct_change(windows.momentum)
    frame["Volume_Pct_Change"] = volume.pct_change().replace([np.inf, -np.inf], np.nan)
    frame["Volume_MA_20"] = volume.rolling(windows.medium_sma).mean()
    frame["Price_To_SMA_20"] = close / frame["SMA_20"] - 1
    frame["High_Low_Range"] = (frame["High"] - frame["Low"]) / close
    frame["Open_Close_Range"] = (frame["Close"] - frame["Open"]) / frame["Open"]
    return frame.replace([np.inf, -np.inf], np.nan)


def complete_feature_rows(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.dropna(subset=FEATURE_COLUMNS)

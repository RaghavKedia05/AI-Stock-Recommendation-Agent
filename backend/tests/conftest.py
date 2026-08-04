import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def deterministic_prices() -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=180, freq="D")
    trend = np.linspace(100, 145, len(dates))
    wave = np.sin(np.arange(len(dates)) / 5) * 4
    close = trend + wave
    return pd.DataFrame(
        {
            "Open": close - 0.5,
            "High": close + 1.5,
            "Low": close - 1.5,
            "Close": close,
            "Adjusted Close": close,
            "Volume": 1_000_000 + np.arange(len(dates)) * 1000,
        },
        index=dates,
    )

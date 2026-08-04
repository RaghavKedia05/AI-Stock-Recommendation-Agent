from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class LabelConfiguration:
    prediction_horizon: int = 5
    buy_threshold: float = 0.02
    sell_threshold: float = -0.02

    def __post_init__(self) -> None:
        if self.prediction_horizon < 1:
            raise ValueError("Prediction horizon must be positive.")
        if self.sell_threshold >= self.buy_threshold:
            raise ValueError("Sell threshold must be lower than buy threshold.")


DEFAULT_LABEL_CONFIGURATION = LabelConfiguration()


def create_recommendation_labels(
    frame: pd.DataFrame, configuration: LabelConfiguration = DEFAULT_LABEL_CONFIGURATION
) -> pd.DataFrame:
    labeled = frame.copy()
    labeled["Future_Return"] = labeled["Close"].shift(-configuration.prediction_horizon) / labeled["Close"] - 1
    labeled["Recommendation"] = np.select(
        [
            labeled["Future_Return"] > configuration.buy_threshold,
            labeled["Future_Return"] < configuration.sell_threshold,
        ],
        ["BUY", "SELL"],
        default="HOLD",
    )
    labeled.loc[labeled["Future_Return"].isna(), "Recommendation"] = pd.NA
    return labeled

from typing import Any

import pandas as pd

from app.core.api_error_handlers import ApplicationError
from app.machine_learning.calculate_technical_indicators import FEATURE_COLUMNS


def generate_prediction(model: Any, metadata: dict[str, Any], feature_frame: pd.DataFrame) -> dict[str, Any]:
    if metadata.get("features") != FEATURE_COLUMNS:
        raise ApplicationError("Saved model feature contract is incompatible.", "model_incompatible", 409)
    complete = feature_frame.dropna(subset=FEATURE_COLUMNS)
    if complete.empty:
        raise ApplicationError("Insufficient history for technical indicators.", "insufficient_data", 422)
    latest = complete.iloc[[-1]]
    recommendation = str(model.predict(latest[FEATURE_COLUMNS])[0])
    probabilities = model.predict_proba(latest[FEATURE_COLUMNS])[0]
    classes = [str(item) for item in model.classes_]
    probability_map = {name: float(value) for name, value in zip(classes, probabilities, strict=True)}
    signals: list[str] = []
    row = latest.iloc[0]
    signals.append(
        f"RSI is {row['RSI_14']:.1f}, "
        + ("overbought" if row["RSI_14"] > 70 else "oversold" if row["RSI_14"] < 30 else "neutral")
    )
    signals.append(
        "MACD is above its signal line" if row["MACD"] > row["MACD_Signal"] else "MACD is below its signal line"
    )
    signals.append(
        "Price is above its 20-day average" if row["Price_To_SMA_20"] > 0 else "Price is below its 20-day average"
    )
    return {
        "recommendation": recommendation,
        "confidence": probability_map[recommendation],
        "probabilities": {name: probability_map.get(name, 0.0) for name in ("BUY", "HOLD", "SELL")},
        "indicators": {name: float(row[name]) for name in FEATURE_COLUMNS},
        "explanation": "; ".join(signals) + ".",
    }

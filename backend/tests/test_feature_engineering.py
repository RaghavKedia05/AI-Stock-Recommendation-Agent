import numpy as np

from app.machine_learning.calculate_technical_indicators import FEATURE_COLUMNS, calculate_technical_indicators


def test_features_are_complete_after_warmup(deterministic_prices) -> None:
    featured = calculate_technical_indicators(deterministic_prices)
    assert set(FEATURE_COLUMNS).issubset(featured.columns)
    assert featured[FEATURE_COLUMNS].iloc[60:].notna().all().all()


def test_features_do_not_change_when_future_rows_are_appended(deterministic_prices) -> None:
    partial = deterministic_prices.iloc[:100]
    partial_features = calculate_technical_indicators(partial)
    full_features = calculate_technical_indicators(deterministic_prices)
    np.testing.assert_allclose(
        partial_features[FEATURE_COLUMNS].iloc[-1], full_features[FEATURE_COLUMNS].iloc[99], equal_nan=True
    )

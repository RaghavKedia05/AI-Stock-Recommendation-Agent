from app.machine_learning.create_recommendation_labels import LabelConfiguration, create_recommendation_labels
from app.machine_learning.preprocess_stock_data import chronological_split


def test_labels_use_configured_future_return(deterministic_prices) -> None:
    configuration = LabelConfiguration(prediction_horizon=5, buy_threshold=0.01, sell_threshold=-0.01)
    labeled = create_recommendation_labels(deterministic_prices, configuration)
    expected = deterministic_prices["Close"].iloc[5] / deterministic_prices["Close"].iloc[0] - 1
    assert labeled["Future_Return"].iloc[0] == expected
    assert labeled["Recommendation"].tail(5).isna().all()


def test_chronological_split_has_no_overlap(deterministic_prices) -> None:
    split = chronological_split(deterministic_prices)
    assert split.train.index.max() < split.validation.index.min() < split.test.index.min()
    assert len(split.train) + len(split.validation) + len(split.test) == len(deterministic_prices)

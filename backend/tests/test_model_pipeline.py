from pathlib import Path

from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.machine_learning.create_recommendation_labels import LabelConfiguration, create_recommendation_labels
from app.machine_learning.generate_stock_recommendation import generate_prediction
from app.machine_learning.save_trained_model import load_trained_model, save_trained_model
from app.machine_learning.train_recommendation_models import train_and_compare_models


def test_train_serialize_and_predict(deterministic_prices) -> None:
    configuration = LabelConfiguration(prediction_horizon=3, buy_threshold=0.005, sell_threshold=-0.005)
    featured = calculate_technical_indicators(deterministic_prices)
    labeled = create_recommendation_labels(featured, configuration)
    model, metadata = train_and_compare_models(labeled, configuration, "TEST")
    artifact_directory = Path("saved_models/test_artifacts")
    save_trained_model(model, metadata, artifact_directory)
    loaded_model, loaded_metadata = load_trained_model(artifact_directory)
    result = generate_prediction(loaded_model, loaded_metadata, featured)
    assert result["recommendation"] in {"BUY", "HOLD", "SELL"}
    assert abs(sum(result["probabilities"].values()) - 1) < 1e-8
    assert loaded_metadata["test_metrics"]["macro_f1"] >= 0

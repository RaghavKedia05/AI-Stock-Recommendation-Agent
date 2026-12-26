from typing import Any

import pandas as pd

from app.core.application_settings import get_application_settings
from app.machine_learning.create_recommendation_labels import LabelConfiguration, create_recommendation_labels
from app.machine_learning.save_trained_model import load_trained_model, save_trained_model
from app.machine_learning.train_recommendation_models import train_and_compare_models


def load_or_train_model(
    featured: pd.DataFrame, configuration: LabelConfiguration, ticker: str
) -> tuple[Any, dict[str, Any]]:
    """Reuse the saved model when it matches this stock and settings, otherwise train a new one."""
    directory = get_application_settings().model_directory
    try:
        model, metadata = load_trained_model(directory)
        if (
            metadata.get("ticker") == ticker
            and metadata.get("prediction_horizon") == configuration.prediction_horizon
            and metadata.get("buy_threshold") == configuration.buy_threshold
            and metadata.get("sell_threshold") == configuration.sell_threshold
        ):
            return model, metadata
    except FileNotFoundError:
        pass
    labeled = create_recommendation_labels(featured, configuration)
    model, metadata = train_and_compare_models(labeled, configuration, ticker)
    save_trained_model(model, metadata, directory)
    return model, metadata

from datetime import UTC, datetime
from typing import Any

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.machine_learning.calculate_technical_indicators import FEATURE_COLUMNS
from app.machine_learning.create_recommendation_labels import LabelConfiguration
from app.machine_learning.evaluate_recommendation_model import evaluate_predictions
from app.machine_learning.preprocess_stock_data import chronological_split

RANDOM_SEED = 42
MODEL_VERSION = "1.0.0"


def model_candidates() -> dict[str, Any]:
    return {
        "Logistic Regression": Pipeline(
            [
                ("scale", StandardScaler()),
                ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_SEED)),
            ]
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=250,
            min_samples_leaf=3,
            class_weight="balanced_subsample",
            random_state=RANDOM_SEED,
            n_jobs=1,
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=150, learning_rate=0.05, max_depth=3, random_state=RANDOM_SEED
        ),
    }


def train_and_compare_models(
    labeled_features: pd.DataFrame,
    label_configuration: LabelConfiguration,
    ticker: str,
) -> tuple[Any, dict[str, Any]]:
    usable = labeled_features.dropna(subset=FEATURE_COLUMNS + ["Recommendation"]).copy()
    split = chronological_split(usable)
    results: dict[str, Any] = {}
    fitted_models: dict[str, Any] = {}
    for name, candidate in model_candidates().items():
        candidate.fit(split.train[FEATURE_COLUMNS], split.train["Recommendation"])
        results[name] = evaluate_predictions(
            split.validation["Recommendation"].to_numpy(),
            candidate.predict(split.validation[FEATURE_COLUMNS]),
        )
        fitted_models[name] = candidate
    selected_name = max(results, key=lambda name: results[name]["macro_f1"])
    selected_model = fitted_models[selected_name]
    test_metrics = evaluate_predictions(
        split.test["Recommendation"].to_numpy(),
        selected_model.predict(split.test[FEATURE_COLUMNS]),
    )
    metadata = {
        "model_name": selected_name,
        "model_version": MODEL_VERSION,
        "ticker": ticker,
        "created_at": datetime.now(UTC).isoformat(),
        "features": FEATURE_COLUMNS,
        "prediction_horizon": label_configuration.prediction_horizon,
        "buy_threshold": label_configuration.buy_threshold,
        "sell_threshold": label_configuration.sell_threshold,
        "training_period": [str(split.train.index.min()), str(split.train.index.max())],
        "validation_period": [str(split.validation.index.min()), str(split.validation.index.max())],
        "testing_period": [str(split.test.index.min()), str(split.test.index.max())],
        "sample_counts": {"train": len(split.train), "validation": len(split.validation), "test": len(split.test)},
        "class_distribution": usable["Recommendation"].value_counts().to_dict(),
        "candidate_validation_metrics": results,
        "test_metrics": test_metrics,
        "parameters": selected_model.get_params(),
    }
    return selected_model, metadata

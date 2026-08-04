import json
from pathlib import Path
from typing import Any

import joblib


def save_trained_model(model: Any, metadata: dict[str, Any], directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, directory / "recommendation_model.joblib")
    (directory / "recommendation_model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def load_trained_model(directory: Path) -> tuple[Any, dict[str, Any]]:
    model_path = directory / "recommendation_model.joblib"
    metadata_path = directory / "recommendation_model_metadata.json"
    if not model_path.exists() or not metadata_path.exists():
        raise FileNotFoundError("No trained model is available. Train a model first.")
    return joblib.load(model_path), json.loads(metadata_path.read_text(encoding="utf-8"))

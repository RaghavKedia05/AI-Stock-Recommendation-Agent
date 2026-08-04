from typing import Any

import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

CLASS_NAMES = ["BUY", "HOLD", "SELL"]


def evaluate_predictions(actual: np.ndarray, predicted: np.ndarray) -> dict[str, Any]:
    report = classification_report(actual, predicted, labels=CLASS_NAMES, output_dict=True, zero_division=0)
    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "macro_precision": float(report["macro avg"]["precision"]),
        "macro_recall": float(report["macro avg"]["recall"]),
        "macro_f1": float(report["macro avg"]["f1-score"]),
        "per_class": {
            name: {
                "precision": float(report[name]["precision"]),
                "recall": float(report[name]["recall"]),
                "f1": float(report[name]["f1-score"]),
                "support": int(report[name]["support"]),
            }
            for name in CLASS_NAMES
        },
        "confusion_matrix": confusion_matrix(actual, predicted, labels=CLASS_NAMES).tolist(),
    }

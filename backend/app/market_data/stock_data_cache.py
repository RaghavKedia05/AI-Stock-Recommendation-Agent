import hashlib
import json
import time
from pathlib import Path

import pandas as pd


class StockDataCache:
    def __init__(self, directory: Path, ttl_seconds: int):
        self.directory = directory
        self.ttl_seconds = ttl_seconds
        self.directory.mkdir(parents=True, exist_ok=True)

    def _paths(self, key: str) -> tuple[Path, Path]:
        digest = hashlib.sha256(key.encode()).hexdigest()
        return self.directory / f"{digest}.csv", self.directory / f"{digest}.json"

    def get(self, key: str) -> tuple[pd.DataFrame, dict[str, str | None]] | None:
        csv_path, metadata_path = self._paths(key)
        if not csv_path.exists() or not metadata_path.exists():
            return None
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if time.time() - metadata["created_at"] > self.ttl_seconds:
            return None
        frame = pd.read_csv(csv_path, parse_dates=["Date"])
        return frame.set_index("Date"), metadata.get("details", {})

    def set(self, key: str, frame: pd.DataFrame, details: dict[str, str | None]) -> None:
        csv_path, metadata_path = self._paths(key)
        frame.to_csv(csv_path, index_label="Date")
        metadata_path.write_text(json.dumps({"created_at": time.time(), "details": details}), encoding="utf-8")

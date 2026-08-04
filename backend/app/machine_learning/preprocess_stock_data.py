from dataclasses import dataclass

import pandas as pd


@dataclass
class ChronologicalSplit:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame


def chronological_split(
    frame: pd.DataFrame, train_fraction: float = 0.70, validation_fraction: float = 0.15
) -> ChronologicalSplit:
    if not frame.index.is_monotonic_increasing:
        frame = frame.sort_index()
    if len(frame) < 30:
        raise ValueError("At least 30 complete observations are required.")
    train_end = int(len(frame) * train_fraction)
    validation_end = train_end + int(len(frame) * validation_fraction)
    return ChronologicalSplit(frame.iloc[:train_end], frame.iloc[train_end:validation_end], frame.iloc[validation_end:])

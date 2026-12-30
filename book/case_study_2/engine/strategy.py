from __future__ import annotations

import pandas as pd


def raw_target_weight(row: pd.Series, config: dict) -> tuple[float, str]:
    """Translate current features into a next-bar target weight."""
    if not bool(row["feature_ready"]):
        return 0.0, "insufficient_history"
    if row["sma_short"] > row["sma_long"] and row["momentum"] > 0:
        return float(config["max_target_weight"]), "trend_confirmed"
    return 0.0, "trend_not_confirmed"


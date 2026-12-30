from __future__ import annotations

import numpy as np
import pandas as pd


TRADING_DAYS_PER_YEAR = 252


def build_features(frame: pd.DataFrame, config: dict) -> pd.DataFrame:
    data = frame.copy()
    data["date"] = pd.to_datetime(data["date"])
    data = data.sort_values("date").reset_index(drop=True)

    short_window = int(config["short_window"])
    long_window = int(config["long_window"])
    vol_window = int(config["volatility_window"])
    momentum_window = int(config["momentum_window"])

    data["return"] = data["close"].pct_change().fillna(0.0)
    data["benchmark_return"] = data["benchmark_close"].pct_change().fillna(0.0)
    data["sma_short"] = data["close"].rolling(short_window).mean()
    data["sma_long"] = data["close"].rolling(long_window).mean()
    data["momentum"] = data["close"].pct_change(momentum_window)
    data["realized_volatility"] = (
        data["return"].rolling(vol_window).std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)
    )
    data["feature_ready"] = data[["sma_short", "sma_long", "momentum", "realized_volatility"]].notna().all(axis=1)
    return data


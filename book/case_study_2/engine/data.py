from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {"date", "close", "benchmark_close", "spread_bps", "volume"}


def load_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def generate_market_data(config: dict[str, Any]) -> pd.DataFrame:
    """Create a deterministic local price panel for the engine preview."""
    rng = np.random.default_rng(int(config["seed"]))
    trading_days = int(config["trading_days"])
    dates = pd.bdate_range("2025-01-02", periods=trading_days)

    regimes = np.select(
        [
            np.arange(trading_days) < 85,
            np.arange(trading_days) < 160,
            np.arange(trading_days) < 215,
        ],
        [0.00065, -0.00035, 0.00015],
        default=0.00055,
    )
    volatility = np.select(
        [
            np.arange(trading_days) < 85,
            np.arange(trading_days) < 160,
            np.arange(trading_days) < 215,
        ],
        [0.008, 0.015, 0.011],
        default=0.009,
    )
    shocks = np.zeros(trading_days)
    shocks[[97, 118, 177]] = [-0.045, -0.032, 0.027]

    asset_returns = regimes + rng.normal(0, volatility, trading_days) + shocks
    benchmark_returns = 0.00028 + 0.62 * asset_returns + rng.normal(0, 0.006, trading_days)

    close = 100 * np.cumprod(1 + asset_returns)
    benchmark_close = 100 * np.cumprod(1 + benchmark_returns)
    spread_bps = np.clip(3.5 + volatility * 650 + rng.normal(0, 0.8, trading_days), 2.0, 18.0)
    volume = rng.integers(80_000, 240_000, trading_days)

    return pd.DataFrame(
        {
            "date": dates,
            "close": close.round(4),
            "benchmark_close": benchmark_close.round(4),
            "spread_bps": spread_bps.round(3),
            "volume": volume,
        }
    )


def validate_market_data(frame: pd.DataFrame) -> dict[str, Any]:
    missing_columns = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing_columns:
        raise ValueError(f"missing required columns: {missing_columns}")

    data = frame.copy()
    data["date"] = pd.to_datetime(data["date"])
    if data["date"].duplicated().any():
        raise ValueError("market data contains duplicate dates")
    if not data["date"].is_monotonic_increasing:
        raise ValueError("market data dates must be increasing")
    if data[list(REQUIRED_COLUMNS - {"date"})].isna().any().any():
        raise ValueError("market data contains missing numeric values")
    if not np.isfinite(data[["close", "benchmark_close", "spread_bps", "volume"]].to_numpy()).all():
        raise ValueError("market data contains non-finite values")
    if (data[["close", "benchmark_close", "spread_bps", "volume"]] <= 0).any().any():
        raise ValueError("prices, spreads, and volume must be positive")

    return {
        "rows": int(len(data)),
        "start": data["date"].min().date().isoformat(),
        "end": data["date"].max().date().isoformat(),
        "missing_values": int(data.isna().sum().sum()),
        "date_index_monotonic": True,
        "finite_values": True,
    }


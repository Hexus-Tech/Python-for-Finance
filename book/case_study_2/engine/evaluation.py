from __future__ import annotations

import numpy as np
import pandas as pd


TRADING_DAYS_PER_YEAR = 252
ANNUAL_RISK_FREE_RATE = 0.0


def max_drawdown(series: pd.Series) -> float:
    wealth = series / series.iloc[0]
    drawdown = wealth / wealth.cummax() - 1
    return float(drawdown.min())


def evaluate(equity_curve: pd.DataFrame, trades: pd.DataFrame) -> dict:
    equity = equity_curve.copy()
    equity["strategy_return"] = equity["nav"].pct_change()
    equity["buy_hold_return"] = equity["close"].pct_change().fillna(0.0)
    equity["benchmark_return"] = equity["benchmark_close"].pct_change().fillna(0.0)

    total_return = equity["nav"].iloc[-1] / equity["nav"].iloc[0] - 1
    buy_hold_return = equity["close"].iloc[-1] / equity["close"].iloc[0] - 1
    benchmark_return = equity["benchmark_close"].iloc[-1] / equity["benchmark_close"].iloc[0] - 1
    strategy_returns = equity["strategy_return"].dropna()
    periodic_volatility = strategy_returns.std(ddof=1)
    annual_volatility = periodic_volatility * np.sqrt(TRADING_DAYS_PER_YEAR)
    annual_return = (1 + total_return) ** (TRADING_DAYS_PER_YEAR / max(len(equity) - 1, 1)) - 1
    periodic_risk_free_rate = (1 + ANNUAL_RISK_FREE_RATE) ** (1 / TRADING_DAYS_PER_YEAR) - 1
    excess_returns = strategy_returns - periodic_risk_free_rate
    sharpe = (
        np.nan
        if periodic_volatility == 0
        else np.sqrt(TRADING_DAYS_PER_YEAR) * excess_returns.mean() / periodic_volatility
    )

    total_notional = 0.0 if trades.empty else trades["notional"].abs().sum()
    average_nav = equity["nav"].mean()
    return {
        "total_return": float(total_return),
        "annual_return": float(annual_return),
        "annual_volatility": float(annual_volatility),
        "sharpe_ratio": float(sharpe),
        "sharpe_annual_risk_free_rate": float(ANNUAL_RISK_FREE_RATE),
        "max_drawdown": max_drawdown(equity["nav"]),
        "buy_hold_return": float(buy_hold_return),
        "benchmark_return": float(benchmark_return),
        "trade_count": int(len(trades)),
        "turnover_to_average_nav": float(total_notional / average_nav),
        "ending_nav": float(equity["nav"].iloc[-1]),
    }

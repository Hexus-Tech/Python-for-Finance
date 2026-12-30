from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class RiskDecision:
    target_weight: float
    reason: str


class RiskManager:
    def __init__(self, config: dict):
        self.max_target_weight = float(config["max_target_weight"])
        self.volatility_ceiling = float(config["volatility_ceiling"])
        self.drawdown_stop = float(config["drawdown_stop"])

    def apply(self, raw_weight: float, signal_reason: str, row: pd.Series, drawdown: float) -> RiskDecision:
        if not bool(row["feature_ready"]):
            return RiskDecision(0.0, "risk:insufficient_history")
        if drawdown <= -self.drawdown_stop:
            return RiskDecision(0.0, "risk:drawdown_stop")
        if row["realized_volatility"] > self.volatility_ceiling:
            capped = min(raw_weight, self.max_target_weight * 0.35)
            return RiskDecision(capped, "risk:volatility_throttle")
        return RiskDecision(min(raw_weight, self.max_target_weight), f"risk:accepted:{signal_reason}")


from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CostModel:
    commission_bps: float
    slippage_bps: float

    def fill_price(self, side: str, reference_price: float) -> float:
        adjustment = self.slippage_bps / 10_000
        if side == "BUY":
            return reference_price * (1 + adjustment)
        if side == "SELL":
            return reference_price * (1 - adjustment)
        raise ValueError(f"unsupported side: {side}")

    def commission(self, notional: float) -> float:
        return abs(notional) * self.commission_bps / 10_000


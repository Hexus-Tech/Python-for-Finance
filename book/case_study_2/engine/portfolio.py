from __future__ import annotations

from dataclasses import asdict, dataclass

from .execution import CostModel


@dataclass
class TradeRecord:
    date: str
    side: str
    units: float
    fill_price: float
    notional: float
    commission: float
    cash_after: float
    units_after: float
    reason: str


class Portfolio:
    def __init__(self, initial_cash: float, min_trade_notional: float):
        self.initial_cash = float(initial_cash)
        self.cash = float(initial_cash)
        self.units = 0.0
        self.high_water_mark = float(initial_cash)
        self.min_trade_notional = float(min_trade_notional)
        self.trades: list[TradeRecord] = []

    def nav(self, price: float) -> float:
        return self.cash + self.units * price

    def drawdown(self, price: float) -> float:
        nav = self.nav(price)
        self.high_water_mark = max(self.high_water_mark, nav)
        return nav / self.high_water_mark - 1

    def trade_to_weight(
        self,
        date: str,
        target_weight: float,
        price: float,
        cost_model: CostModel,
        reason: str,
        rebalance_tolerance: float,
    ) -> dict:
        nav_before = self.nav(price)
        target_value = nav_before * float(target_weight)
        current_value = self.units * price
        current_weight = 0.0 if nav_before == 0 else current_value / nav_before
        delta_value = target_value - current_value
        if abs(float(target_weight) - current_weight) < rebalance_tolerance or abs(delta_value) < self.min_trade_notional:
            return {
                "date": date,
                "trade_executed": False,
                "side": "HOLD",
                "target_weight": float(target_weight),
                "nav_after_trade": nav_before,
                "cash_after": self.cash,
                "units_after": self.units,
                "reason": reason,
            }

        side = "BUY" if delta_value > 0 else "SELL"
        fill_price = cost_model.fill_price(side, price)
        desired_units = delta_value / fill_price

        if side == "BUY":
            cost_per_unit = fill_price * (1 + cost_model.commission_bps / 10_000)
            max_affordable_units = max(self.cash, 0.0) / cost_per_unit
            desired_units = min(desired_units, max_affordable_units)
        else:
            desired_units = max(desired_units, -self.units)

        notional = desired_units * fill_price
        commission = cost_model.commission(notional)
        self.cash -= notional + commission
        self.units += desired_units

        trade = TradeRecord(
            date=date,
            side=side,
            units=round(float(desired_units), 8),
            fill_price=round(float(fill_price), 6),
            notional=round(float(abs(notional)), 6),
            commission=round(float(commission), 6),
            cash_after=round(float(self.cash), 6),
            units_after=round(float(self.units), 8),
            reason=reason,
        )
        self.trades.append(trade)
        nav_after = self.nav(price)
        return {
            "date": date,
            "trade_executed": True,
            "side": side,
            "target_weight": float(target_weight),
            "nav_after_trade": nav_after,
            "cash_after": self.cash,
            "units_after": self.units,
            "reason": reason,
        }

    def trade_records(self) -> list[dict]:
        return [asdict(trade) for trade in self.trades]

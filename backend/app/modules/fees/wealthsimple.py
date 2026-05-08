from dataclasses import dataclass

from app.modules.protocol import FeeModel


@dataclass
class WealthsimpleFeeModel:
    fx_fee_pct: float = 0.015
    commission_domestic: float = 0.0
    commission_us: float = 0.0
    commission_intl: float = 0.0

    def estimate_round_trip_cost(self, amount: float, currency: str, exchange: str) -> float:
        buy = self.estimate_buy_cost(amount, currency, exchange)
        sell = self.estimate_sell_cost(amount, currency, exchange)
        return buy + sell

    def estimate_buy_cost(self, amount: float, currency: str, exchange: str) -> float:
        commission = self._commission_for_exchange(exchange)
        fx = self._fx_fee(amount, currency)
        return commission + fx

    def estimate_sell_cost(self, amount: float, currency: str, exchange: str) -> float:
        commission = self._commission_for_exchange(exchange)
        fx = self._fx_fee(amount, currency)
        return commission + fx

    def _commission_for_exchange(self, exchange: str) -> float:
        exchange_upper = exchange.upper()
        if exchange_upper in ("TSX", "TSXV"):
            return self.commission_domestic
        if exchange_upper in ("NASDAQ", "NYSE", "XNAS", "XNYS"):
            return self.commission_us
        return self.commission_intl

    def _fx_fee(self, amount: float, currency: str) -> float:
        if currency.upper() == "CAD":
            return 0.0
        return round(amount * self.fx_fee_pct, 2)

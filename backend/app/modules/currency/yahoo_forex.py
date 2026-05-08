import yfinance as yf

from app.modules.protocol import CurrencyConverter


class YahooForexConverter:
    _cache: dict[str, float] = {}

    async def get_rate(self, from_currency: str, to_currency: str) -> float:
        if from_currency == to_currency:
            return 1.0
        pair = f"{from_currency}{to_currency}=X"
        if pair in self._cache:
            return self._cache[pair]
        try:
            ticker = yf.Ticker(pair)
            hist = ticker.history(period="1d")
            if not hist.empty:
                rate = float(hist["Close"].iloc[-1])
                self._cache[pair] = rate
                return rate
        except Exception:
            pass
        return self._fallback_rate(from_currency, to_currency)

    async def convert(self, amount: float, from_currency: str, to_currency: str) -> float:
        rate = await self.get_rate(from_currency, to_currency)
        return round(amount * rate, 2)

    def _fallback_rate(self, from_currency: str, to_currency: str) -> float:
        rates = {"USDCAD": 1.36, "EURCAD": 1.48, "GBPCAD": 1.72, "EURUSD": 1.08, "GBPUSD": 1.26}
        pair = f"{from_currency}{to_currency}"
        if pair in rates:
            return rates[pair]
        inverse = f"{to_currency}{from_currency}"
        if inverse in rates:
            return 1.0 / rates[inverse]
        return 1.0

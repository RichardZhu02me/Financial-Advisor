from app.core.container import registry
from app.modules.protocol import Fundamentals


class FundamentalAnalyzer:
    async def get_fundamentals(self, ticker: str) -> Fundamentals:
        provider = registry.get("data_provider")
        return await provider.get_fundamentals(ticker)

    async def analyze(self, ticker: str) -> dict:
        fundamentals = await self.get_fundamentals(ticker)
        scores = {}
        if fundamentals.pe_ratio is not None:
            if fundamentals.pe_ratio < 15:
                scores["pe_ratio"] = "undervalued"
            elif fundamentals.pe_ratio < 25:
                scores["pe_ratio"] = "fair"
            else:
                scores["pe_ratio"] = "overvalued"
        if fundamentals.eps_growth_yoy is not None:
            scores["growth"] = "strong" if fundamentals.eps_growth_yoy > 0.1 else "moderate" if fundamentals.eps_growth_yoy > 0 else "negative"
        if fundamentals.debt_to_equity is not None:
            scores["debt"] = "low" if fundamentals.debt_to_equity < 0.5 else "moderate" if fundamentals.debt_to_equity < 1.5 else "high"
        return {"fundamentals": fundamentals, "scores": scores}

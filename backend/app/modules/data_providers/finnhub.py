from datetime import datetime

import finnhub

from app.modules.protocol import DataProvider, Fundamentals, HistoricalData, NewsArticle


class FinnhubProvider:
    def __init__(self, api_key: str):
        self.client = finnhub.Client(api_key=api_key)

    async def get_historical(self, ticker: str, period: str = "1y") -> HistoricalData:
        import asyncio
        data = await asyncio.to_thread(
            self.client.stock_candles, ticker, "D", *self._period_to_dates(period)
        )
        prices = []
        if data.get("s") == "ok":
            for i in range(len(data["t"])):
                prices.append({
                    "date": datetime.fromtimestamp(data["t"][i]).isoformat(),
                    "open": round(float(data["o"][i]), 2),
                    "high": round(float(data["h"][i]), 2),
                    "low": round(float(data["l"][i]), 2),
                    "close": round(float(data["c"][i]), 2),
                    "volume": int(data["v"][i]),
                })
        return HistoricalData(ticker=ticker, currency="USD", exchange="", prices=prices)

    async def get_fundamentals(self, ticker: str) -> Fundamentals:
        import asyncio
        metric_data = await asyncio.to_thread(self.client.company_basic_financials, ticker, "all")
        metric = metric_data.get("metric", {})
        return Fundamentals(
            ticker=ticker,
            currency="USD",
            exchange="",
            pe_ratio=metric.get("peBasicExclExtraTTM"),
            eps=metric.get("epsTTM"),
            market_cap=metric.get("marketCapitalization"),
            dividend_yield=metric.get("dividendYieldIndicatedAnnual"),
        )

    async def get_news(self, ticker: str, max_articles: int = 10) -> list[NewsArticle]:
        import asyncio
        news = await asyncio.to_thread(self.client.company_news, ticker, "2025-01-01", datetime.now().strftime("%Y-%m-%d"))
        articles = []
        for item in news[:max_articles]:
            articles.append(NewsArticle(
                title=item.get("headline", ""),
                published=datetime.fromtimestamp(item.get("datetime", 0)),
                summary=item.get("summary", ""),
                source=item.get("source", "Finnhub"),
                url=item.get("url", ""),
            ))
        return articles

    async def search_tickers(self, query: str) -> list[dict]:
        import asyncio
        result = await asyncio.to_thread(self.client.symbols, "US")
        return [
            {"symbol": r["symbol"], "name": r["description"], "exchange": r["mic"], "type": r["type"]}
            for r in result if query.upper() in r["symbol"] or query.lower() in r["description"].lower()
        ][:10]

    def _period_to_dates(self, period: str) -> tuple[int, int]:
        from datetime import timedelta
        end = int(datetime.now().timestamp())
        days = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730, "5y": 1825}
        start = int((datetime.now() - timedelta(days=days.get(period, 365))).timestamp())
        return start, end

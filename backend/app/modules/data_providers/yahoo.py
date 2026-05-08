from datetime import datetime

import yfinance as yf

from app.modules.protocol import DataProvider, Fundamentals, HistoricalData, NewsArticle


def _parse_currency(ticker_str: str) -> str:
    suffix_map = {".TO": "CAD", ".V": "CAD", ".L": "GBP", ".DE": "EUR"}
    for suffix, currency in suffix_map.items():
        if ticker_str.upper().endswith(suffix):
            return currency
    return "USD"


def _parse_exchange(ticker_str: str) -> str:
    suffix_map = {".TO": "TSX", ".V": "TSXV", ".L": "LSE", ".DE": "XETRA"}
    for suffix, exchange in suffix_map.items():
        if ticker_str.upper().endswith(suffix):
            return exchange
    return "NASDAQ"


class YahooFinanceProvider:
    async def get_historical(self, ticker: str, period: str = "1y") -> HistoricalData:
        t = yf.Ticker(ticker)
        df = t.history(period=period)
        prices = []
        for idx, row in df.iterrows():
            prices.append({
                "date": idx.isoformat() if hasattr(idx, "isoformat") else str(idx),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]),
            })
        return HistoricalData(
            ticker=ticker,
            currency=_parse_currency(ticker),
            exchange=_parse_exchange(ticker),
            prices=prices,
        )

    async def get_fundamentals(self, ticker: str) -> Fundamentals:
        t = yf.Ticker(ticker)
        info = t.info
        return Fundamentals(
            ticker=ticker,
            currency=_parse_currency(ticker),
            exchange=_parse_exchange(ticker),
            pe_ratio=info.get("trailingPE"),
            forward_pe=info.get("forwardPE"),
            eps=info.get("trailingEps"),
            eps_growth_yoy=info.get("earningsGrowth"),
            revenue=info.get("totalRevenue"),
            revenue_growth_yoy=info.get("revenueGrowth"),
            market_cap=info.get("marketCap"),
            debt_to_equity=info.get("debtToEquity"),
            roe=info.get("returnOnEquity"),
            profit_margin=info.get("profitMargins"),
            dividend_yield=info.get("dividendYield"),
            pb_ratio=info.get("priceToBook"),
            ps_ratio=info.get("priceToSalesTrailing12Months"),
            sector=info.get("sector"),
            industry=info.get("industry"),
            description=info.get("longBusinessSummary"),
            fifty_two_week_high=info.get("fiftyTwoWeekHigh"),
            fifty_two_week_low=info.get("fiftyTwoWeekLow"),
            avg_volume=info.get("averageVolume"),
            beta=info.get("beta"),
        )

    async def get_news(self, ticker: str, max_articles: int = 10) -> list[NewsArticle]:
        t = yf.Ticker(ticker)
        news_data = t.news or []
        articles = []
        for item in news_data[:max_articles]:
            content = item.get("content", item)
            title = content.get("title", "")
            pub = content.get("pubDate", content.get("published", ""))
            published = datetime.now()
            if pub:
                try:
                    published = datetime.fromisoformat(pub.replace("Z", "+00:00"))
                except (ValueError, TypeError):
                    published = datetime.now()
            articles.append(NewsArticle(
                title=title,
                published=published,
                summary=content.get("summary", content.get("description", "")),
                source=content.get("provider", {}).get("displayName", "Yahoo Finance"),
                url=content.get("link", content.get("url", "")),
            ))
        return articles

    async def search_tickers(self, query: str) -> list[dict]:
        result = []
        try:
            search = yf.Search(query)
            for quote in search.quotes or []:
                result.append({
                    "symbol": quote.get("symbol"),
                    "name": quote.get("shortname") or quote.get("longname"),
                    "exchange": quote.get("exchange"),
                    "type": quote.get("quoteType"),
                })
        except Exception:
            pass
        return result

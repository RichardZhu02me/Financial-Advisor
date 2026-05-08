from fastapi import APIRouter

from app.core.container import registry

router = APIRouter()


@router.get("/search")
async def search_tickers(query: str):
    provider = registry.get("data_provider")
    return await provider.search_tickers(query)


@router.get("/{ticker}")
async def get_stock_overview(ticker: str):
    provider = registry.get("data_provider")
    fundamentals = await provider.get_fundamentals(ticker)
    return fundamentals


@router.get("/{ticker}/fundamentals")
async def get_fundamentals(ticker: str):
    analyzer = registry.get("fundamental_analyzer")
    return await analyzer.analyze(ticker)


@router.get("/{ticker}/technical")
async def get_technical(ticker: str):
    analyzer = registry.get("technical_analyzer")
    return await analyzer.analyze(ticker)


@router.get("/{ticker}/sentiment")
async def get_sentiment(ticker: str):
    analyzer = registry.get("sentiment_analyzer")
    return await analyzer.analyze(ticker)


@router.get("/{ticker}/history")
async def get_history(ticker: str, period: str = "1y"):
    provider = registry.get("data_provider")
    return await provider.get_historical(ticker, period)


@router.get("/{ticker}/explain/{metric}")
async def explain_metric(ticker: str, metric: str):
    provider = registry.get("data_provider")
    llm = registry.get("llm_provider")
    fundamentals = await provider.get_fundamentals(ticker)
    value = getattr(fundamentals, metric, None)
    if value is None:
        return {"error": f"Metric '{metric}' not found", "ticker": ticker}
    sector = fundamentals.sector or "Unknown"
    context = f"Sector: {sector}. Industry: {fundamentals.industry or 'N/A'}"
    explanation = await llm.explain_metric(metric, value, ticker, context)
    return {"ticker": ticker, "metric": metric, "value": value, "explanation": explanation}

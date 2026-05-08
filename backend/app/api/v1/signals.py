from fastapi import APIRouter, Query

from app.core.container import registry
from app.modules.protocol import SignalResult

router = APIRouter()


@router.get("/{ticker}")
async def get_signal(ticker: str) -> SignalResult:
    generator = registry.get("signal_generator")
    return await generator.evaluate(ticker)


@router.get("")
async def get_watchlist_signals(tickers: str = Query("", description="Comma-separated tickers")):
    generator = registry.get("signal_generator")
    symbol_list = [t.strip().upper() for t in tickers.split(",") if t.strip()]
    results = []
    for symbol in symbol_list:
        try:
            result = await generator.evaluate(symbol)
            results.append(result)
        except Exception as e:
            results.append({"ticker": symbol, "error": str(e)})
    return results

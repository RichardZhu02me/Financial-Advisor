from fastapi import APIRouter, HTTPException

from app.core.container import registry
from app.modules.protocol import ComparisonReport

router = APIRouter()


@router.get("/{owned}/vs/{candidate}")
async def compare_stocks(owned: str, candidate: str) -> ComparisonReport:
    analyzer = registry.get("competition_analyzer")
    return await analyzer.compare(owned, candidate)


@router.get("/{ticker}/competitors")
async def find_competitors(ticker: str, limit: int = 5):
    analyzer = registry.get("competition_analyzer")
    competitors = await analyzer.find_competitors(ticker, limit=limit)
    return {"ticker": ticker, "competitors": competitors}

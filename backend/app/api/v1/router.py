from fastapi import APIRouter

from app.api.v1 import portfolio, stocks, signals, competition, assistant

api_v1_router = APIRouter()
api_v1_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_v1_router.include_router(stocks.router, prefix="/stocks", tags=["stocks"])
api_v1_router.include_router(signals.router, prefix="/signals", tags=["signals"])
api_v1_router.include_router(competition.router, prefix="/competition", tags=["competition"])
api_v1_router.include_router(assistant.router, prefix="/assistant", tags=["assistant"])

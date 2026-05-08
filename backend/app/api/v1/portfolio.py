from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.container import registry
from app.modules.protocol import PortfolioSummary

router = APIRouter()


@router.get("")
async def get_portfolio() -> PortfolioSummary:
    service = registry.get("portfolio_service")
    return await service.get_summary()


@router.post("/import")
async def import_csv(file: UploadFile = File(...)) -> dict:
    content = await file.read()
    text = content.decode("utf-8")
    service = registry.get("portfolio_service")
    count = await service.import_csv(text)
    return {"imported": count, "message": f"Imported {count} holdings"}

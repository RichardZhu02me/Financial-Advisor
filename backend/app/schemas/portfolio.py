from pydantic import BaseModel


class HoldingResponse(BaseModel):
    symbol: str
    exchange: str
    name: str
    quantity: float
    currency: str
    book_value_cad: float
    market_value: float
    gain_loss_cad: float = 0.0
    gain_loss_pct: float = 0.0


class PortfolioResponse(BaseModel):
    total_book_value_cad: float
    total_market_value_cad: float
    total_gain_loss_cad: float
    gain_loss_percent: float
    holdings: list[HoldingResponse]
    currency_exposure: dict[str, float]
    etf_allocation_pct: float

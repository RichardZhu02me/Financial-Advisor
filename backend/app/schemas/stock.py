from pydantic import BaseModel


class MetricExplanation(BaseModel):
    ticker: str
    metric: str
    value: float
    explanation: str


class SignalResponse(BaseModel):
    ticker: str
    signal: str
    confidence: float
    score: float
    reasons: list[str]

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Protocol


@dataclass
class HistoricalData:
    ticker: str
    currency: str
    exchange: str
    prices: list[dict]  # [{date, open, high, low, close, volume}, ...]


@dataclass
class Fundamentals:
    ticker: str
    currency: str
    exchange: str
    pe_ratio: float | None = None
    forward_pe: float | None = None
    eps: float | None = None
    eps_growth_yoy: float | None = None
    revenue: float | None = None
    revenue_growth_yoy: float | None = None
    market_cap: float | None = None
    debt_to_equity: float | None = None
    roe: float | None = None
    profit_margin: float | None = None
    dividend_yield: float | None = None
    pb_ratio: float | None = None
    ps_ratio: float | None = None
    sector: str | None = None
    industry: str | None = None
    description: str | None = None
    fifty_two_week_high: float | None = None
    fifty_two_week_low: float | None = None
    avg_volume: float | None = None
    beta: float | None = None


@dataclass
class NewsArticle:
    title: str
    published: datetime
    summary: str
    source: str
    url: str
    sentiment_score: float = 0.0


@dataclass
class SentimentResult:
    ticker: str
    overall_score: float
    articles: list[NewsArticle] = field(default_factory=list)


@dataclass
class TechnicalIndicators:
    ticker: str
    rsi_14: float | None = None
    macd: float | None = None
    macd_signal: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    volume_trend: float | None = None  # positive = increasing


@dataclass
class SignalResult:
    ticker: str
    signal: str  # STRONG_BUY | BUY | HOLD | SELL | STRONG_SELL
    confidence: float  # 0.0 - 1.0
    score: float
    reasons: list[str] = field(default_factory=list)


@dataclass
class ComparisonReport:
    owned_ticker: str
    candidate_ticker: str
    winner: str
    metrics: dict[str, tuple[float | None, float | None]]
    fee_impact: str | None = None
    reasoning: str = ""
    report: str = ""


@dataclass
class PortfolioHolding:
    account_name: str
    account_type: str
    symbol: str
    exchange: str
    quantity: float
    currency: str
    book_value_cad: float
    market_value: float
    market_value_currency: str
    market_price: float


@dataclass
class PortfolioSummary:
    total_book_value_cad: float
    total_market_value_cad: float
    total_gain_loss_cad: float
    gain_loss_percent: float
    holdings: list[PortfolioHolding]
    currency_exposure: dict[str, float]
    etf_allocation_pct: float


@dataclass
class LLMResponse:
    content: str
    provider: str
    model: str | None = None


@dataclass
class WebSearchResult:
    title: str
    url: str
    content: str


class DataProvider(Protocol):
    async def get_historical(self, ticker: str, period: str = "1y") -> HistoricalData: ...
    async def get_fundamentals(self, ticker: str) -> Fundamentals: ...
    async def get_news(self, ticker: str, max_articles: int = 10) -> list[NewsArticle]: ...
    async def search_tickers(self, query: str) -> list[dict]: ...


class CurrencyConverter(Protocol):
    async def convert(self, amount: float, from_currency: str, to_currency: str) -> float: ...
    async def get_rate(self, from_currency: str, to_currency: str) -> float: ...


class FeeModel(Protocol):
    def estimate_round_trip_cost(self, amount: float, currency: str, exchange: str) -> float: ...
    def estimate_buy_cost(self, amount: float, currency: str, exchange: str) -> float: ...
    def estimate_sell_cost(self, amount: float, currency: str, exchange: str) -> float: ...


class SignalGenerator(Protocol):
    async def evaluate(self, ticker: str) -> SignalResult: ...


class CompetitionAnalyzer(Protocol):
    async def find_competitors(self, ticker: str, limit: int = 5) -> list[str]: ...
    async def compare(self, owned: str, candidate: str) -> ComparisonReport: ...


class LLMProvider(Protocol):
    async def explain_metric(self, metric: str, value: float, ticker: str, context: str) -> str: ...
    async def generate_report(self, prompt: str, context: dict | None = None) -> str: ...
    async def ask(self, prompt: str, context: dict | None = None) -> LLMResponse: ...


class WebSearchProvider(Protocol):
    async def search(self, query: str, max_results: int = 5) -> list[WebSearchResult]: ...

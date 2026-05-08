from typing import Any

from app.core.config import settings


class ModuleRegistry:
    def __init__(self):
        self._providers: dict[str, Any] = {}

    def register(self, key: str, instance: Any):
        self._providers[key] = instance

    def get(self, key: str) -> Any:
        instance = self._providers.get(key)
        if instance is None:
            raise KeyError(f"Module '{key}' not registered")
        return instance

    def get_optional(self, key: str) -> Any | None:
        return self._providers.get(key)


registry = ModuleRegistry()


def create_data_provider():
    provider_name = settings.data_provider
    if provider_name == "yahoo":
        from app.modules.data_providers.yahoo import YahooFinanceProvider
        return YahooFinanceProvider()
    elif provider_name == "finnhub":
        from app.modules.data_providers.finnhub import FinnhubProvider
        return FinnhubProvider(api_key=settings.finnhub_api_key)
    raise ValueError(f"Unknown data provider: {provider_name}")


def create_currency_converter():
    from app.modules.currency.yahoo_forex import YahooForexConverter
    return YahooForexConverter()


def create_fee_model():
    from app.modules.fees.wealthsimple import WealthsimpleFeeModel
    return WealthsimpleFeeModel(
        fx_fee_pct=settings.fx_fee_pct,
        commission_domestic=settings.commission_domestic,
        commission_us=settings.commission_us,
        commission_intl=settings.commission_intl,
    )


def create_llm_provider():
    provider_name = settings.llm_provider
    if provider_name == "openrouter":
        from app.modules.llm.openrouter import OpenRouterProvider
        return OpenRouterProvider(api_key=settings.openrouter_api_key, model=settings.openrouter_model)
    elif provider_name == "ollama":
        from app.modules.llm.ollama import OllamaProvider
        return OllamaProvider(base_url=settings.ollama_base_url, model=settings.ollama_model)
    else:
        from app.modules.llm.templates import TemplateProvider
        return TemplateProvider()


def create_web_search_provider():
    provider_name = settings.web_search_provider
    if provider_name == "tavily":
        from app.modules.web_search.tavily import TavilyProvider
        return TavilyProvider(api_key=settings.tavily_api_key)
    elif provider_name == "duckduckgo":
        from app.modules.web_search.duckduckgo import DuckDuckGoProvider
        return DuckDuckGoProvider()
    else:
        return None


def init_modules():
    registry.register("data_provider", create_data_provider())
    registry.register("currency_converter", create_currency_converter())
    registry.register("fee_model", create_fee_model())
    registry.register("llm_provider", create_llm_provider())
    registry.register("web_search_provider", create_web_search_provider())

    from app.modules.analyzers.fundamental import FundamentalAnalyzer
    from app.modules.analyzers.technical import TechnicalAnalyzer
    from app.modules.analyzers.sentiment import SentimentAnalyzer
    from app.modules.signals.composite import CompositeSignalGenerator
    from app.modules.competition.analyzer import CompetitionAnalyzer
    from app.modules.portfolio.service import PortfolioService
    from app.modules.portfolio.csv_importer import CSVImporter

    registry.register("fundamental_analyzer", FundamentalAnalyzer())
    registry.register("technical_analyzer", TechnicalAnalyzer())
    registry.register("sentiment_analyzer", SentimentAnalyzer())
    registry.register("signal_generator", CompositeSignalGenerator())
    registry.register("competition_analyzer", CompetitionAnalyzer())
    registry.register("portfolio_service", PortfolioService())
    registry.register("csv_importer", CSVImporter())

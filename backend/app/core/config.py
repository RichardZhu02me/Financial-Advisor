from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Financial Advisor"
    debug: bool = True
    secret_key: str = "dev-secret-key-change-in-production"

    auth_enabled: bool = False
    access_token_expire_minutes: int = 60

    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/finadvisor"

    llm_provider: str = "template"
    openrouter_api_key: str = ""
    openrouter_model: str = "openrouter/free"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:26b"

    data_provider: str = "yahoo"
    finnhub_api_key: str = ""

    web_search_provider: str = "duckduckgo"
    tavily_api_key: str = ""

    fx_fee_pct: float = 0.015
    commission_domestic: float = 0.0
    commission_us: float = 0.0
    commission_intl: float = 0.0

    base_currency: str = "CAD"
    etf_min_allocation_pct: float = 50.0
    etf_benchmark_ticker: str = "XEQT.TO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

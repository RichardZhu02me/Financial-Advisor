from app.modules.protocol import LLMProvider, LLMResponse


METRIC_EXPLANATIONS = {
    "pe_ratio": (
        "P/E (Price-to-Earnings) Ratio: This compares the stock price to the company's earnings per share. "
        "{value:.1f} means you pay ${value:.1f} for every $1 of earnings. "
        "{comparison} The sector average is {sector_avg}. "
        "{action}"
    ),
    "eps": (
        "EPS (Earnings Per Share): This is the company's profit divided by outstanding shares. "
        "${value:.2f} per share. {comparison}"
    ),
    "debt_to_equity": (
        "Debt-to-Equity Ratio: Measures how much debt the company uses vs shareholder equity. "
        "{value:.2f} means {interpretation}. Values under 0.5 are conservative, over 2.0 is aggressive."
    ),
    "roe": (
        "ROE (Return on Equity): How efficiently the company generates profit from shareholder money. "
        "{value*100:.1f}% {comparison} Above 15% is generally considered strong."
    ),
    "profit_margin": (
        "Profit Margin: The percentage of revenue that becomes profit. "
        "{value*100:.1f}% {comparison} Above 15% is generally healthy."
    ),
    "dividend_yield": (
        "Dividend Yield: Annual dividend as a percentage of stock price. "
        "{value*100:.2f}%. {comparison} This provides income regardless of stock price movement."
    ),
    "eps_growth_yoy": (
        "EPS Growth (Year-over-Year): How much earnings grew compared to last year. "
        "{value*100:.1f}% change. Positive growth suggests the company is expanding."
    ),
    "revenue_growth_yoy": (
        "Revenue Growth: How much sales increased year-over-year. "
        "{value*100:.1f}%. Consistent revenue growth is a sign of a healthy business."
    ),
    "beta": (
        "Beta: Measures volatility compared to the overall market. A beta of {value:.2f} means "
        "{interpretation} A beta of 1.0 matches market movement."
    ),
}

SECTOR_AVERAGES = {
    "Technology": {"pe_ratio": 30, "roe": 0.20, "profit_margin": 0.15},
    "Financial Services": {"pe_ratio": 15, "roe": 0.12, "profit_margin": 0.20},
    "Healthcare": {"pe_ratio": 25, "roe": 0.15, "profit_margin": 0.12},
    "Consumer Cyclical": {"pe_ratio": 22, "roe": 0.18, "profit_margin": 0.08},
    "Industrials": {"pe_ratio": 20, "roe": 0.15, "profit_margin": 0.10},
    "Energy": {"pe_ratio": 12, "roe": 0.12, "profit_margin": 0.10},
    "Consumer Defensive": {"pe_ratio": 22, "roe": 0.20, "profit_margin": 0.10},
    "Real Estate": {"pe_ratio": 35, "roe": 0.08, "profit_margin": 0.25},
    "Basic Materials": {"pe_ratio": 18, "roe": 0.12, "profit_margin": 0.10},
    "Communication Services": {"pe_ratio": 25, "roe": 0.15, "profit_margin": 0.12},
    "Utilities": {"pe_ratio": 20, "roe": 0.10, "profit_margin": 0.12},
}

DEFAULT_AVG = {"pe_ratio": 22, "roe": 0.12, "profit_margin": 0.10}


class TemplateProvider:
    async def ask(self, prompt: str, context: dict | None = None) -> LLMResponse:
        return LLMResponse(
            content="LLM is not configured. Set LLM_PROVIDER=openrouter or ollama in your .env file.",
            provider="template",
        )

    async def explain_metric(self, metric: str, value: float, ticker: str, context: str) -> str:
        template = METRIC_EXPLANATIONS.get(metric)
        if template is None:
            return f"Metric '{metric}' with value {value:.2f} for {ticker}. {context}"
        sector_avg = DEFAULT_AVG
        comparison = ""
        action = ""
        if metric == "pe_ratio":
            avg = sector_avg.get("pe_ratio", 22)
            comparison = f"The sector average P/E is {avg}."
            if value < avg:
                comparison += f" {ticker} is cheaper than its sector peers."
                action = "This could indicate an undervalued opportunity, or that the market expects lower growth."
            else:
                comparison += f" {ticker} trades at a premium to the sector."
                action = "The market expects higher future growth, but downside risk is higher if growth disappoints."
        elif metric == "roe":
            avg = sector_avg.get("roe", 0.12)
            comparison = f"The sector average ROE is {avg*100:.1f}%."
            comparison += f" {ticker} is performing {'above' if value > avg else 'below'} the sector."
        elif metric == "profit_margin":
            avg = sector_avg.get("profit_margin", 0.10)
            comparison = f"Sector average: {avg*100:.1f}%."
            comparison += f" {ticker} has {'higher' if value > avg else 'lower'} margins than peers."
        elif metric == "debt_to_equity":
            if value < 0.5:
                interpretation = "the company uses very little debt (conservative)"
            elif value < 1.5:
                interpretation = "the company has a moderate amount of debt"
            else:
                interpretation = "the company uses significant debt (aggressive)"
            return template.format(value=value, interpretation=interpretation)
        elif metric == "beta":
            if value < 0.8:
                interpretation = "the stock is less volatile than the market"
            elif value < 1.2:
                interpretation = "the stock moves roughly in line with the market"
            else:
                interpretation = "the stock is more volatile than the market"
            return template.format(value=value, interpretation=interpretation)
        else:
            comparison = ""
            action = ""
        return template.format(value=value, comparison=comparison, sector_avg=sector_avg.get("pe_ratio", 22), action=action)

    async def generate_report(self, prompt: str, context: dict | None = None) -> str:
        return "LLM is not configured. Set LLM_PROVIDER=openrouter or ollama in your .env file for AI-generated reports."

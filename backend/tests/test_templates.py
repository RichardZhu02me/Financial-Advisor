import pytest
from app.modules.llm.templates import TemplateProvider


class TestTemplateProvider:
    def setup_method(self):
        self.provider = TemplateProvider()

    @pytest.mark.asyncio
    async def test_no_llm_fallback(self):
        result = await self.provider.ask("test prompt")
        assert "not configured" in result.content.lower()

    @pytest.mark.asyncio
    async def test_pe_ratio_explanation(self):
        explanation = await self.provider.explain_metric("pe_ratio", 25.0, "AAPL", "Sector: Technology")
        assert "P/E" in explanation
        assert "AAPL" in explanation
        assert "25" in explanation

    @pytest.mark.asyncio
    async def test_debt_to_equity_low(self):
        explanation = await self.provider.explain_metric("debt_to_equity", 0.3, "MSFT", "Sector: Technology")
        assert "conservative" in explanation.lower() or "low" in explanation.lower()

    @pytest.mark.asyncio
    async def test_debt_to_equity_high(self):
        explanation = await self.provider.explain_metric("debt_to_equity", 3.0, "MSFT", "Sector: Technology")
        assert "aggressive" in explanation.lower()

    @pytest.mark.asyncio
    async def test_beta_explanation(self):
        explanation = await self.provider.explain_metric("beta", 1.5, "TSLA", "Sector: Consumer Cyclical")
        assert "volatile" in explanation.lower()

    @pytest.mark.asyncio
    async def test_unknown_metric(self):
        explanation = await self.provider.explain_metric("unknown_metric", 42.0, "TEST", "Test context")
        assert explanation is not None

from app.core.container import registry
from app.modules.protocol import SignalGenerator, SignalResult
from app.core.config import settings


class CompositeSignalGenerator:
    async def evaluate(self, ticker: str) -> SignalResult:
        data_provider = registry.get("data_provider")
        fee_model = registry.get("fee_model")
        currency_converter = registry.get("currency_converter")

        fundamentals = await data_provider.get_fundamentals(ticker)
        technical = registry.get("technical_analyzer")
        technical_data = await technical.get_indicators(ticker)
        sentiment_data = await registry.get("sentiment_analyzer").get_sentiment(ticker)

        reasons = []
        score = 50.0

        value_score, value_reasons = self._score_value(fundamentals)
        score += value_score * 0.25
        reasons.extend(value_reasons)

        growth_score, growth_reasons = self._score_growth(fundamentals)
        score += growth_score * 0.25
        reasons.extend(growth_reasons)

        tech_score, tech_reasons = self._score_technical(technical_data)
        score += tech_score * 0.20
        reasons.extend(tech_reasons)

        sentiment_score, sentiment_reasons = self._score_sentiment(sentiment_data.overall_score)
        score += sentiment_score * 0.15
        reasons.extend(sentiment_reasons)

        intl_score, intl_reasons = await self._score_international(
            ticker, fundamentals, fee_model, currency_converter
        )
        score += intl_score * 0.15
        reasons.extend(intl_reasons)

        score = max(0.0, min(100.0, score))
        confidence = round(abs(score - 50) / 50, 2)

        if score >= 80:
            signal = "STRONG_BUY"
        elif score >= 60:
            signal = "BUY"
        elif score >= 40:
            signal = "HOLD"
        elif score >= 20:
            signal = "SELL"
        else:
            signal = "STRONG_SELL"

        return SignalResult(
            ticker=ticker,
            signal=signal,
            confidence=confidence,
            score=round(score, 1),
            reasons=reasons[:5],
        )

    def _score_value(self, f) -> tuple[float, list[str]]:
        score = 0.0
        reasons = []
        if f.pe_ratio is not None:
            if f.pe_ratio < 15:
                score += 20
                reasons.append(f"P/E of {f.pe_ratio:.1f} is undervalued")
            elif f.pe_ratio < 25:
                score += 10
                reasons.append(f"P/E of {f.pe_ratio:.1f} is fair")
            else:
                score -= 10
                reasons.append(f"P/E of {f.pe_ratio:.1f} is high")
        if f.dividend_yield is not None and f.dividend_yield > 0.02:
            score += 10
            reasons.append(f"Dividend yield of {f.dividend_yield*100:.1f}% adds income")
        return score, reasons

    def _score_growth(self, f) -> tuple[float, list[str]]:
        score = 0.0
        reasons = []
        if f.eps_growth_yoy is not None:
            if f.eps_growth_yoy > 0.2:
                score += 25
                reasons.append(f"EPS growth of {f.eps_growth_yoy*100:.0f}% is very strong")
            elif f.eps_growth_yoy > 0.1:
                score += 15
                reasons.append(f"EPS growth of {f.eps_growth_yoy*100:.0f}% is solid")
            elif f.eps_growth_yoy > 0:
                score += 5
            else:
                score -= 15
                reasons.append(f"EPS declining by {abs(f.eps_growth_yoy)*100:.0f}%")
        if f.revenue_growth_yoy is not None and f.revenue_growth_yoy > 0.1:
            score += 10
            reasons.append(f"Revenue growing {f.revenue_growth_yoy*100:.0f}% YoY")
        return score, reasons

    def _score_technical(self, t) -> tuple[float, list[str]]:
        score = 0.0
        reasons = []
        if t.rsi_14 is not None:
            if t.rsi_14 < 30:
                score += 20
                reasons.append(f"RSI of {t.rsi_14:.0f} suggests oversold")
            elif t.rsi_14 > 70:
                score -= 15
                reasons.append(f"RSI of {t.rsi_14:.0f} suggests overbought")
            else:
                score += 5
        if t.macd is not None and t.macd_signal is not None:
            if t.macd > t.macd_signal:
                score += 10
                reasons.append("MACD bullish crossover")
            else:
                score -= 10
                reasons.append("MACD bearish crossover")
        if t.sma_50 is not None and t.sma_200 is not None:
            if t.sma_50 > t.sma_200:
                score += 10
            else:
                score -= 10
                reasons.append("Price below 200-day SMA (bearish)")
        return score, reasons

    def _score_sentiment(self, sentiment_score: float) -> tuple[float, list[str]]:
        score = sentiment_score * 50
        reasons = []
        if sentiment_score > 0.15:
            reasons.append("Recent news sentiment is positive")
        elif sentiment_score < -0.15:
            reasons.append("Recent news sentiment is negative")
        else:
            reasons.append("News sentiment is neutral")
        return score, reasons

    async def _score_international(self, ticker: str, f, fee_model, converter) -> tuple[float, list[str]]:
        score = 0.0
        reasons = []
        fx_fee = fee_model.estimate_round_trip_cost(10000, f.currency, f.exchange)
        if fx_fee > 0:
            pct_cost = fx_fee / 10000
            score -= pct_cost * 100
            reasons.append(f"FX fees of {pct_cost*100:.1f}% for non-CAD stock")
        return score, reasons

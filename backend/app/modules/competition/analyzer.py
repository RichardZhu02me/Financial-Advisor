from app.core.container import registry
from app.modules.protocol import ComparisonReport


class CompetitionAnalyzer:
    async def find_competitors(self, ticker: str, limit: int = 5) -> list[str]:
        provider = registry.get("data_provider")
        fundamentals = await provider.get_fundamentals(ticker)
        if not fundamentals.sector:
            return []
        all_tickers = await provider.search_tickers(fundamentals.sector)
        sector_tickers = [t["symbol"] for t in all_tickers if t.get("symbol") and t["symbol"] != ticker]
        scored = []
        for candidate in sector_tickers[:20]:
            try:
                cf = await provider.get_fundamentals(candidate)
                if cf.sector == fundamentals.sector:
                    scored.append((candidate, cf.market_cap or 0))
            except Exception:
                continue
        scored.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in scored[:limit]]

    async def compare(self, owned: str, candidate: str) -> ComparisonReport:
        provider = registry.get("data_provider")
        fee_model = registry.get("fee_model")
        converter = registry.get("currency_converter")

        owned_f = await provider.get_fundamentals(owned)
        candidate_f = await provider.get_fundamentals(candidate)

        metrics = {}
        for key, label in [
            ("pe_ratio", "P/E Ratio"),
            ("forward_pe", "Forward P/E"),
            ("eps_growth_yoy", "EPS Growth (YoY)"),
            ("revenue_growth_yoy", "Revenue Growth (YoY)"),
            ("roe", "ROE"),
            ("debt_to_equity", "Debt/Equity"),
            ("profit_margin", "Profit Margin"),
            ("dividend_yield", "Dividend Yield"),
            ("market_cap", "Market Cap"),
        ]:
            owned_val = getattr(owned_f, key, None)
            cand_val = getattr(candidate_f, key, None)
            metrics[label] = (owned_val, cand_val)

        owned_cost = fee_model.estimate_round_trip_cost(10000, owned_f.currency, owned_f.exchange)
        candidate_cost = fee_model.estimate_round_trip_cost(10000, candidate_f.currency, candidate_f.exchange)

        fee_impact = ""
        if owned_cost or candidate_cost:
            fee_impact = (
                f"Round-trip cost on $10,000: {owned} costs ${owned_cost:.0f} "
                f"({owned_f.currency}), {candidate} costs ${candidate_cost:.0f} "
                f"({candidate_f.currency})"
            )

        owned_score = self._compute_score(owned_f)
        candidate_score = self._compute_score(candidate_f)
        winner = candidate if candidate_score > owned_score else owned

        reasoning = (
            f"{candidate} scores {candidate_score:.1f} vs {owned} at {owned_score:.1f}. "
            f"{fee_impact}" if fee_impact else ""
        )

        report = self._generate_report(owned, candidate, owned_f, candidate_f, owned_score, candidate_score, fee_impact)

        return ComparisonReport(
            owned_ticker=owned,
            candidate_ticker=candidate,
            winner=winner,
            metrics=metrics,
            fee_impact=fee_impact,
            reasoning=reasoning,
            report=report,
        )

    def _compute_score(self, f) -> float:
        score = 50.0
        if f.pe_ratio is not None and f.pe_ratio > 0:
            score += 10 if f.pe_ratio < 20 else -5
        if f.eps_growth_yoy is not None:
            score += min(f.eps_growth_yoy * 100, 25)
        if f.revenue_growth_yoy is not None:
            score += min(f.revenue_growth_yoy * 50, 15)
        if f.roe is not None:
            score += min(f.roe * 50, 15)
        if f.debt_to_equity is not None and f.debt_to_equity < 1:
            score += 10
        return score

    def _generate_report(self, owned, candidate, of, cf, o_score, c_score, fee_impact) -> str:
        lines = [f"## Comparison: {owned} vs {candidate}", ""]
        header = f"| Metric | {owned} | {candidate} |"
        sep = "|--------|--------|------------|"
        lines.append(header)
        lines.append(sep)

        def fmt(val):
            if val is None:
                return "N/A"
            if isinstance(val, float):
                if abs(val) < 1:
                    return f"{val*100:.1f}%"
                return f"{val:,.2f}" if val > 100 else f"{val:.2f}"
            return str(val)

        for label, (ov, cv) in [
            ("P/E Ratio", (of.pe_ratio, cf.pe_ratio)),
            ("EPS Growth", (of.eps_growth_yoy, cf.eps_growth_yoy)),
            ("Revenue Growth", (of.revenue_growth_yoy, cf.revenue_growth_yoy)),
            ("ROE", (of.roe, cf.roe)),
            ("Debt/Equity", (of.debt_to_equity, cf.debt_to_equity)),
            ("Profit Margin", (of.profit_margin, cf.profit_margin)),
        ]:
            lines.append(f"| {label} | {fmt(ov)} | {fmt(cv)} |")

        lines.append("")
        lines.append(f"**Overall Score:** {owned} = {o_score:.1f}, {candidate} = {c_score:.1f}")
        if fee_impact:
            lines.append(f"\n**Fee Impact:** {fee_impact}")
        if c_score > o_score:
            lines.append(f"\n**Recommendation:** Consider {candidate} over {owned}")
        else:
            lines.append(f"\n**Recommendation:** {owned} remains the stronger pick")
        return "\n".join(lines)

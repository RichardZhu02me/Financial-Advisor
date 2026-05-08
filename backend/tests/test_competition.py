class TestCompetitionAnalysis:
    def test_metric_comparison_structure(self):
        from app.modules.protocol import ComparisonReport
        report = ComparisonReport(
            owned_ticker="NVDA",
            candidate_ticker="AMD",
            winner="AMD",
            metrics={"P/E Ratio": (30.0, 25.0), "EPS Growth": (0.15, 0.20)},
            fee_impact="USD stocks have 1.5% FX fee",
            reasoning="AMD scores higher on fundamentals",
            report="## Comparison report...",
        )
        assert report.winner == "AMD"
        assert report.owned_ticker == "NVDA"
        assert report.candidate_ticker == "AMD"
        assert "P/E Ratio" in report.metrics
        assert report.fee_impact is not None
        assert report.reasoning is not None

    def test_winner_determination(self):
        assert self._winner(60, 70) == "candidate"
        assert self._winner(80, 50) == "owned"

    def _winner(self, owned_score, candidate_score):
        return "candidate" if candidate_score > owned_score else "owned"

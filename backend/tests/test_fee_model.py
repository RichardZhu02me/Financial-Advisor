from app.modules.fees.wealthsimple import WealthsimpleFeeModel


class TestWealthsimpleFees:
    def setup_method(self):
        self.fees = WealthsimpleFeeModel(
            fx_fee_pct=0.015,
            commission_domestic=0.0,
            commission_us=0.0,
            commission_intl=0.0,
        )

    def test_cad_stock_no_fx_fee(self):
        cost = self.fees.estimate_buy_cost(10000, "CAD", "TSX")
        assert cost == 0.0

    def test_usd_stock_has_fx_fee(self):
        buy_cost = self.fees.estimate_buy_cost(10000, "USD", "NASDAQ")
        assert buy_cost == 150.0  # 1.5% of 10000

    def test_round_trip_double_fx(self):
        cost = self.fees.estimate_round_trip_cost(10000, "USD", "XNAS")
        assert cost == 300.0  # 1.5% buy + 1.5% sell = 3%

    def test_etf_no_commission(self):
        cost = self.fees.estimate_buy_cost(5000, "CAD", "TSX")
        assert cost == 0.0

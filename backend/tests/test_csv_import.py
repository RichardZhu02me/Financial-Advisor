from app.modules.portfolio.csv_importer import CSVImporter


class TestCSVImporter:
    def setup_method(self):
        self.importer = CSVImporter()

    def test_wealthsimple_format(self, sample_wealthsimple_csv):
        accounts, holdings = self.importer.parse_wealthsimple(sample_wealthsimple_csv)
        assert len(accounts) == 2
        assert len(holdings) == 2
        assert holdings[0].symbol == "NVDA"
        assert holdings[0].exchange == "XNAS"
        assert holdings[0].quantity == 7
        assert holdings[0].currency == "USD"
        assert holdings[0].book_value_cad == 1935.18
        assert holdings[1].symbol == "XEQT"
        assert holdings[1].exchange == "XTSE"
        assert holdings[1].quantity == 238

    def test_generic_csv_format(self, sample_generic_csv):
        accounts, holdings = self.importer.parse_generic_csv(sample_generic_csv)
        assert len(accounts) == 1
        assert len(holdings) == 2
        assert holdings[0].symbol == "AAPL"
        assert holdings[0].quantity == 10

    def test_wealthsimple_strips_footer(self):
        csv_with_footer = (
            'Account Name,Account Type,Account Number,Symbol,Exchange,Quantity,Market Price,'
            'Market Price Currency,Book Value (CAD)\n'
            '"Test","Test","123","AAPL","NASDAQ","10","150","USD","1500"\n'
            '"As of 2026-05-07 20:24 GMT-04:00"\n'
        )
        accounts, holdings = self.importer.parse_wealthsimple(csv_with_footer)
        assert len(holdings) == 1

    def test_empty_csv_returns_empty(self):
        accounts, holdings = self.importer.parse_wealthsimple("Account Name,Symbol\n")
        assert len(holdings) == 0

import csv
import io
from datetime import datetime

from app.modules.portfolio.models import Account, Holding


class CSVImporter:
    def parse_wealthsimple(self, csv_content: str) -> tuple[list[Account], list[Holding]]:
        reader = csv.DictReader(io.StringIO(csv_content))
        account_map: dict[str, Account] = {}
        holdings = []
        for row in reader:
            if not row.get("Symbol"):
                continue
            if "As of" in row.get("Account Name", "") or "As of" in row.get("Symbol", ""):
                continue
            acct_name = row.get("Account Name", "").strip()
            acct_type = row.get("Account Type", "").strip()
            acct_num = row.get("Account Number", "").strip()
            if not acct_name:
                continue
            if acct_name not in account_map:
                account_map[acct_name] = Account(
                    name=acct_name,
                    account_type=acct_type,
                    account_number=acct_num,
                )
            try:
                qty = float(row.get("Quantity", 0))
            except (ValueError, TypeError):
                qty = 0
            try:
                price = float(row.get("Market Price", 0))
            except (ValueError, TypeError):
                price = 0
            try:
                book_cad = float(row.get("Book Value (CAD)", 0))
            except (ValueError, TypeError):
                book_cad = 0
            try:
                book_local = float(row.get("Book Value (Market)", 0) or row.get("Book Value (CAD)", 0))
            except (ValueError, TypeError):
                book_local = book_cad
            holdings.append(Holding(
                symbol=row.get("Symbol", "").strip(),
                exchange=self._parse_exchange(row.get("Exchange", "").strip()),
                name=row.get("Name", "").strip(),
                security_type=row.get("Security Type", "EQUITY").strip(),
                quantity=qty,
                currency=row.get("Market Price Currency", "USD").strip(),
                book_value_cad=book_cad,
                book_value_local=book_local,
                market_price=price,
            ))
        return list(account_map.values()), holdings

    def parse_generic_csv(self, csv_content: str) -> tuple[list[Account], list[Holding]]:
        reader = csv.DictReader(io.StringIO(csv_content))
        account = Account(name="Default", account_type="Trade", account_number="000")
        holdings = []
        for row in reader:
            try:
                qty = float(row.get("Quantity", row.get("Shares", 0)))
            except (ValueError, TypeError):
                qty = 0
            holdings.append(Holding(
                symbol=row.get("Symbol", row.get("Ticker", "")).strip().upper(),
                exchange="NASDAQ",
                name=row.get("Name", ""),
                quantity=qty,
                currency=row.get("Currency", "USD"),
                book_value_cad=float(row.get("Cost Basis", row.get("Book Value", 0))),
                market_price=float(row.get("Price", row.get("Market Price", 0))),
            ))
        return [account], holdings

    def _parse_exchange(self, exchange: str) -> str:
        mapping = {
            "NASDAQ": "XNAS",
            "NYSE": "XNYS",
            "TSX": "XTSE",
            "TSXV": "XTSX",
        }
        return mapping.get(exchange.upper(), exchange.upper())

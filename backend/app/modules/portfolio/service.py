from app.core.config import settings
from app.core.container import registry
from app.modules.protocol import PortfolioHolding, PortfolioSummary
from app.modules.portfolio.models import Account, Holding, WatchlistItem


class PortfolioService:
    async def import_csv(self, csv_content: str) -> int:
        from app.core.database import async_session_factory
        csv_importer = registry.get("csv_importer")
        accounts, holdings = csv_importer.parse_wealthsimple(csv_content)
        if not holdings:
            accounts, holdings = csv_importer.parse_generic_csv(csv_content)
        async with async_session_factory() as session:
            await session.execute(Holding.__table__.delete())
            await session.execute(Account.__table__.delete())
            for acct in accounts:
                session.add(acct)
                await session.flush()
                for h in holdings:
                    h.account_id = acct.id
                    session.add(h)
            await session.commit()
            return len(holdings)

    async def get_summary(self) -> PortfolioSummary:
        from app.core.database import async_session_factory
        from sqlalchemy import select
        async with async_session_factory() as session:
            result = await session.execute(select(Holding))
            holdings = result.scalars().all()
        provider = registry.get("data_provider")
        converter = registry.get("currency_converter")
        fee_model = registry.get("fee_model")

        total_book = 0.0
        total_market = 0.0
        currency_exp = {}
        etf_value = 0.0
        total_value = 0.0
        portfolio_holdings = []

        for h in holdings:
            try:
                hist = await provider.get_historical(h.symbol, period="1d")
                if hist.prices:
                    mp = hist.prices[-1]["close"]
                else:
                    mp = h.market_price
            except Exception:
                mp = h.market_price

            mkt_value = mp * h.quantity
            if h.currency != "CAD":
                mkt_cad = await converter.convert(mkt_value, h.currency, "CAD")
                price_cad = await converter.convert(mp, h.currency, "CAD")
            else:
                mkt_cad = mkt_value
                price_cad = mp

            curr_key = h.currency or "USD"
            currency_exp[curr_key] = currency_exp.get(curr_key, 0) + mkt_cad

            book_cad = h.book_value_cad or 0
            total_book += book_cad
            total_market += mkt_cad
            total_value += mkt_cad

            if "etf" in (h.security_type or "").lower() or "etf" in (h.name or "").lower() or h.symbol in ("XEQT", "VGRO", "VBAL", "VEQT", "VFV", "XAW", "VXC", "ZSP", "XIU"):
                etf_value += mkt_cad

            phole = PortfolioHolding(
                account_name="",
                account_type="",
                symbol=h.symbol,
                exchange=h.exchange,
                quantity=h.quantity,
                currency=h.currency,
                book_value_cad=round(book_cad, 2),
                market_value=round(mkt_value, 2),
                market_value_currency=h.currency,
                market_price=round(price_cad, 2) if h.currency != "CAD" else round(mp, 2),
            )
            portfolio_holdings.append(phole)

        gain = total_market - total_book
        gain_pct = (gain / total_book * 100) if total_book > 0 else 0.0
        etf_pct = (etf_value / total_market * 100) if total_market > 0 else 0.0

        return PortfolioSummary(
            total_book_value_cad=round(total_book, 2),
            total_market_value_cad=round(total_market, 2),
            total_gain_loss_cad=round(gain, 2),
            gain_loss_percent=round(gain_pct, 2),
            holdings=portfolio_holdings,
            currency_exposure=currency_exp,
            etf_allocation_pct=round(etf_pct, 2),
        )

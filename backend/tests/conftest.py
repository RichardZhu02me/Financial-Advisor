import pytest


@pytest.fixture
def sample_wealthsimple_csv() -> str:
    return (
        'Account Name,Account Type,Account Classification,Account Number,Symbol,Exchange,MIC,Name,'
        'Security Type,Quantity,Position Direction,Market Price,Market Price Currency,'
        'Book Value (CAD),Book Value Currency (CAD),Book Value (Market),Book Value Currency (Market),'
        'Market Value,Market Value Currency,Market Unrealized Returns,Market Unrealized Returns Currency\n'
        '"Non-registered","Non-registered","Trade","HQ8YXBH05CAD","NVDA","NASDAQ","XNAS","NVIDIA Corp","EQUITY",'
        '"7","LONG","211.85","USD","1935.18","CAD","1354.31","USD","1483.02","USD","128.71","USD"\n'
        '"TFSA","TFSA","Trade","HQ7WQWJK6CAD","XEQT","TSX","XTSE","iShares Core Equity ETF Portfolio",'
        '"EXCHANGE_TRADED_FUND","238","LONG","42.97","CAD","8340.86","CAD","8340.86","CAD","10226.86","CAD","1886.00","CAD"\n'
    )


@pytest.fixture
def sample_generic_csv() -> str:
    return "Symbol,Quantity,Cost Basis,Currency,Price\nAAPL,10,1500,USD,180\nMSFT,5,2000,USD,420\n"


@pytest.fixture
async def mock_data_provider():
    from app.modules.data_providers.yahoo import YahooFinanceProvider
    return YahooFinanceProvider()

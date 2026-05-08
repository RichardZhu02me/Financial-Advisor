import pandas as pd
import pandas_ta as ta

from app.core.container import registry
from app.modules.protocol import TechnicalIndicators


class TechnicalAnalyzer:
    async def get_indicators(self, ticker: str) -> TechnicalIndicators:
        provider = registry.get("data_provider")
        hist = await provider.get_historical(ticker, period="1y")
        df = pd.DataFrame(hist.prices)
        if df.empty:
            return TechnicalIndicators(ticker=ticker)
        closes = df["close"]

        rsi = ta.rsi(closes, length=14)
        macd_result = ta.macd(closes)
        sma50 = ta.sma(closes, length=50)
        sma200 = ta.sma(closes, length=200) if len(closes) >= 200 else None

        volume_series = df["volume"]
        vol_sma = ta.sma(volume_series, length=20)
        vol_trend = None
        if vol_sma is not None and len(vol_sma) > 1:
            vol_trend = float(vol_sma.iloc[-1] / vol_sma.iloc[-2] - 1) if vol_sma.iloc[-2] != 0 else 0

        macd_line = macd_result.get("MACD_12_26_9") if macd_result is not None else None
        signal_line = macd_result.get("MACDs_12_26_9") if macd_result is not None else None

        return TechnicalIndicators(
            ticker=ticker,
            rsi_14=float(rsi.iloc[-1]) if rsi is not None and not rsi.empty else None,
            macd=float(macd_line.iloc[-1]) if macd_line is not None and not macd_line.empty else None,
            macd_signal=float(signal_line.iloc[-1]) if signal_line is not None and not signal_line.empty else None,
            sma_50=float(sma50.iloc[-1]) if sma50 is not None and not sma50.empty else None,
            sma_200=float(sma200.iloc[-1]) if sma200 is not None and not sma200.empty else None,
            volume_trend=vol_trend,
        )

    async def analyze(self, ticker: str) -> dict:
        indicators = await self.get_indicators(ticker)
        signals = []
        if indicators.rsi_14 is not None:
            if indicators.rsi_14 < 30:
                signals.append("oversold")
            elif indicators.rsi_14 > 70:
                signals.append("overbought")
            else:
                signals.append("neutral_rsi")
        if indicators.macd and indicators.macd_signal:
            if indicators.macd > indicators.macd_signal:
                signals.append("bullish_macd")
            else:
                signals.append("bearish_macd")
        if indicators.sma_50 and indicators.sma_200:
            if indicators.sma_50 > indicators.sma_200:
                signals.append("golden_cross")
            else:
                signals.append("death_cross")
        return {"indicators": indicators, "signals": signals}

"use client";

import { useEffect, useState } from "react";
import { getWatchlistSignals } from "@/lib/api";
import type { SignalResult } from "@/lib/types";

const DEFAULT_WATCHLIST = ["NVDA", "AMD", "GOOG", "MSFT", "AAPL", "NBIS", "XEQT"];

export default function SignalsPage() {
  const [signals, setSignals] = useState<SignalResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [tickersInput, setTickersInput] = useState(DEFAULT_WATCHLIST.join(", "));

  const load = async (tickers: string[]) => {
    setLoading(true);
    try {
      const data = await getWatchlistSignals(tickers);
      setSignals(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(DEFAULT_WATCHLIST); }, []);

  const handleCustom = () => {
    const tickers = tickersInput.split(",").map((t) => t.trim().toUpperCase()).filter(Boolean);
    if (tickers.length) load(tickers);
  };

  const signalColors: Record<string, string> = {
    STRONG_BUY: "border-green-500 bg-green-50",
    BUY: "border-green-400 bg-green-50",
    HOLD: "border-yellow-400 bg-yellow-50",
    SELL: "border-red-400 bg-red-50",
    STRONG_SELL: "border-red-500 bg-red-50",
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Buy/Sell Signals</h1>

      <div className="flex gap-3">
        <input
          value={tickersInput}
          onChange={(e) => setTickersInput(e.target.value)}
          placeholder="NVDA, AMD, GOOG..."
          className="flex-1 rounded border px-3 py-2 text-sm"
        />
        <button onClick={handleCustom} className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">
          Analyze
        </button>
      </div>

      {loading && <p className="text-center text-gray-400">Analyzing...</p>}

      <div className="space-y-3">
        {signals.map((s) => (
          <div key={s.ticker} className={`rounded-lg border-l-4 p-4 ${signalColors[s.signal] || "border-gray-200 bg-white"}`}>
            <div className="flex items-center justify-between">
              <a href={`/stocks/${s.ticker}`} className="text-lg font-bold text-blue-600 hover:underline">{s.ticker}</a>
              <span className={`rounded px-3 py-1 text-sm font-bold ${
                s.signal.includes("BUY") ? "bg-green-200 text-green-900" :
                s.signal.includes("SELL") ? "bg-red-200 text-red-900" :
                "bg-yellow-200 text-yellow-900"
              }`}>{s.signal}</span>
            </div>
            <div className="mt-1 flex gap-4 text-sm text-gray-600">
              <span>Score: {s.score}</span>
              <span>Confidence: {(s.confidence * 100).toFixed(0)}%</span>
            </div>
            <ul className="mt-2 text-sm text-gray-700">
              {s.reasons.map((r, i) => <li key={i} className="list-inside list-disc">{r}</li>)}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}

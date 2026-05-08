"use client";

import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { getStockOverview, getTechnical, getSentiment, getSignal, explainMetric } from "@/lib/api";
import type { Fundamentals } from "@/lib/types";

export default function StockDetail() {
  const { ticker } = useParams<{ ticker: string }>();
  const [fundamentals, setFundamentals] = useState<Fundamentals | null>(null);
  const [technical, setTechnical] = useState<any>(null);
  const [sentiment, setSentiment] = useState<any>(null);
  const [signal, setSignal] = useState<any>(null);
  const [explanation, setExplanation] = useState<string | null>(null);
  const [explaining, setExplaining] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!ticker) return;
    async function load() {
      try {
        const [f, t, s, sig] = await Promise.all([
          getStockOverview(ticker),
          getTechnical(ticker),
          getSentiment(ticker),
          getSignal(ticker),
        ]);
        setFundamentals(f);
        setTechnical(t);
        setSentiment(s);
        setSignal(sig);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [ticker]);

  const handleExplain = useCallback(async (metric: string) => {
    setExplaining(metric);
    try {
      const res = await explainMetric(ticker, metric);
      setExplanation(res.explanation);
    } catch {
      setExplanation("Failed to load explanation.");
    } finally {
      setExplaining(null);
    }
  }, [ticker]);

  if (loading) return <div className="py-20 text-center text-gray-400">Loading {ticker}...</div>;

  const metrics = [
    { key: "pe_ratio", label: "P/E Ratio", value: fundamentals?.pe_ratio },
    { key: "forward_pe", label: "Forward P/E", value: fundamentals?.forward_pe },
    { key: "eps", label: "EPS", value: fundamentals?.eps, fmt: (v: number) => `$${v.toFixed(2)}` },
    { key: "eps_growth_yoy", label: "EPS Growth (YoY)", value: fundamentals?.eps_growth_yoy, fmt: (v: number) => `${(v * 100).toFixed(1)}%` },
    { key: "revenue_growth_yoy", label: "Revenue Growth", value: fundamentals?.revenue_growth_yoy, fmt: (v: number) => `${(v * 100).toFixed(1)}%` },
    { key: "debt_to_equity", label: "Debt/Equity", value: fundamentals?.debt_to_equity },
    { key: "roe", label: "ROE", value: fundamentals?.roe, fmt: (v: number) => `${(v * 100).toFixed(1)}%` },
    { key: "profit_margin", label: "Profit Margin", value: fundamentals?.profit_margin, fmt: (v: number) => `${(v * 100).toFixed(1)}%` },
    { key: "dividend_yield", label: "Dividend Yield", value: fundamentals?.dividend_yield, fmt: (v: number) => `${(v * 100).toFixed(2)}%` },
    { key: "beta", label: "Beta", value: fundamentals?.beta },
    { key: "market_cap", label: "Market Cap", value: fundamentals?.market_cap, fmt: (v: number) => `$${(v / 1e9).toFixed(1)}B` },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <h1 className="text-2xl font-bold">{ticker}</h1>
        {signal && (
          <span className={`rounded px-3 py-1 text-sm font-bold ${
            signal.signal.includes("BUY") ? "bg-green-100 text-green-800" :
            signal.signal.includes("SELL") ? "bg-red-100 text-red-800" :
            "bg-yellow-100 text-yellow-800"
          }`}>
            {signal.signal}
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {fundamentals?.description && (
          <div className="col-span-full rounded-lg border bg-white p-4">
            <p className="text-sm text-gray-600">{fundamentals.description.slice(0, 500)}...</p>
          </div>
        )}

        <div className="rounded-lg border bg-white p-4">
          <h2 className="mb-3 font-semibold">Fundamentals</h2>
          <div className="space-y-2">
            {metrics.map((m) => (
              <div key={m.key}>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">{m.label}</span>
                  <span className="font-medium">
                    {m.value != null ? (m.fmt ? m.fmt(m.value) : m.value.toFixed(2)) : "N/A"}
                  </span>
                </div>
                <button
                  onClick={() => handleExplain(m.key)}
                  className="text-xs text-blue-500 hover:underline"
                >
                  {explaining === m.key ? "Loading..." : "Explain"}
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-4">
          {technical && (
            <div className="rounded-lg border bg-white p-4">
              <h2 className="mb-3 font-semibold">Technical</h2>
              <div className="space-y-1 text-sm">
                <p>RSI (14): <span className="font-medium">{technical.indicators?.rsi_14?.toFixed(1) || "N/A"}</span></p>
                <p>MACD: <span className="font-medium">{technical.indicators?.macd?.toFixed(2) || "N/A"}</span></p>
                <p>SMA 50: <span className="font-medium">{technical.indicators?.sma_50?.toFixed(2) || "N/A"}</span></p>
                <p>SMA 200: <span className="font-medium">{technical.indicators?.sma_200?.toFixed(2) || "N/A"}</span></p>
              </div>
            </div>
          )}

          {sentiment && (
            <div className="rounded-lg border bg-white p-4">
              <h2 className="mb-3 font-semibold">News Sentiment</h2>
              <p className={`text-lg font-bold ${
                sentiment.score > 0.15 ? "text-green-600" : sentiment.score < -0.15 ? "text-red-600" : "text-yellow-600"
              }`}>
                {sentiment.label} ({sentiment.score.toFixed(3)})
              </p>
              <p className="text-sm text-gray-500">{sentiment.article_count} recent articles</p>
            </div>
          )}
        </div>
      </div>

      {explanation && (
        <div className="rounded-lg border bg-blue-50 p-4 text-sm text-blue-900">
          <h3 className="mb-1 font-semibold">Explanation</h3>
          <p>{explanation}</p>
          <button onClick={() => setExplanation(null)} className="mt-2 text-xs text-blue-600 hover:underline">Dismiss</button>
        </div>
      )}

      <div className="flex gap-4">
        <a href={`/stocks/${ticker}/competition`} className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">
          Find Competitors
        </a>
      </div>
    </div>
  );
}

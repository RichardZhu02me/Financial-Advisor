"use client";

import { useEffect, useState } from "react";
import { getPortfolio, getWatchlistSignals } from "@/lib/api";
import type { PortfolioSummary, SignalResult } from "@/lib/types";

export default function Dashboard() {
  const [portfolio, setPortfolio] = useState<PortfolioSummary | null>(null);
  const [signals, setSignals] = useState<SignalResult[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [pf, sig] = await Promise.all([
          getPortfolio(),
          getWatchlistSignals(["NVDA", "GOOG", "NBIS", "XEQT"]).catch(() => []),
        ]);
        setPortfolio(pf);
        setSignals(Array.isArray(sig) ? sig : []);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <div className="text-center py-20 text-gray-400">Loading dashboard...</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Dashboard</h1>

      {portfolio && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <StatCard label="Total Value (CAD)" value={`$${portfolio.total_market_value_cad.toLocaleString()}`} />
          <StatCard label="Gain/Loss" value={`$${portfolio.total_gain_loss_cad.toLocaleString()}`} color={portfolio.total_gain_loss_cad >= 0 ? "text-green-600" : "text-red-600"} />
          <StatCard label="Return" value={`${portfolio.gain_loss_percent.toFixed(1)}%`} color={portfolio.gain_loss_percent >= 0 ? "text-green-600" : "text-red-600"} />
          <StatCard label="ETF Allocation" value={`${portfolio.etf_allocation_pct.toFixed(0)}%`} />
        </div>
      )}

      {signals.length > 0 && (
        <section>
          <h2 className="mb-3 text-xl font-semibold">Signals</h2>
          <div className="space-y-2">
            {signals.map((s) => (
              <SignalCard key={s.ticker} signal={s} />
            ))}
          </div>
        </section>
      )}

      {(!portfolio || portfolio.holdings.length === 0) && (
        <div className="rounded-lg border-2 border-dashed p-12 text-center text-gray-400">
          <p className="mb-2 text-lg">No portfolio data yet</p>
          <a href="/portfolio" className="text-blue-600 underline">Import your Wealthsimple CSV</a>
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value, color }: { label: string; value: string; color?: string }) {
  return (
    <div className="rounded-lg border bg-white p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className={`text-2xl font-bold ${color || "text-gray-900"}`}>{value}</p>
    </div>
  );
}

function SignalCard({ signal }: { signal: SignalResult }) {
  const colors: Record<string, string> = {
    STRONG_BUY: "text-green-700 bg-green-50 border-green-200",
    BUY: "text-green-600 bg-green-50 border-green-200",
    HOLD: "text-yellow-600 bg-yellow-50 border-yellow-200",
    SELL: "text-red-600 bg-red-50 border-red-200",
    STRONG_SELL: "text-red-700 bg-red-50 border-red-200",
  };
  return (
    <div className={`rounded-lg border p-3 ${colors[signal.signal] || "border-gray-200"}`}>
      <div className="flex items-center justify-between">
        <span className="font-bold">{signal.ticker}</span>
        <span className="rounded bg-white/80 px-2 py-0.5 text-sm font-semibold">{signal.signal}</span>
      </div>
      <p className="mt-1 text-sm opacity-80">Confidence: {(signal.confidence * 100).toFixed(0)}% | Score: {signal.score}</p>
      <ul className="mt-1 text-xs opacity-70">
        {signal.reasons.map((r, i) => <li key={i}>{r}</li>)}
      </ul>
    </div>
  );
}

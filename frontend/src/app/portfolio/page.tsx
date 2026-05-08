"use client";

import { useCallback, useEffect, useState } from "react";
import { getPortfolio, importCsv } from "@/lib/api";
import type { PortfolioSummary } from "@/lib/types";

export default function PortfolioPage() {
  const [portfolio, setPortfolio] = useState<PortfolioSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [importing, setImporting] = useState(false);

  const load = useCallback(async () => {
    try {
      const pf = await getPortfolio();
      setPortfolio(pf);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImporting(true);
    try {
      await importCsv(file);
      await load();
    } catch (err) {
      alert("Import failed");
    } finally {
      setImporting(false);
    }
  };

  if (loading) return <div className="py-20 text-center text-gray-400">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Portfolio</h1>
        <label className="cursor-pointer rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">
          {importing ? "Importing..." : "Import CSV"}
          <input type="file" accept=".csv" className="hidden" onChange={handleImport} disabled={importing} />
        </label>
      </div>

      {portfolio && (
        <>
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            <div className="rounded-lg border bg-white p-4">
              <p className="text-sm text-gray-500">Book Value (CAD)</p>
              <p className="text-xl font-bold">${portfolio.total_book_value_cad.toLocaleString()}</p>
            </div>
            <div className="rounded-lg border bg-white p-4">
              <p className="text-sm text-gray-500">Market Value (CAD)</p>
              <p className="text-xl font-bold">${portfolio.total_market_value_cad.toLocaleString()}</p>
            </div>
            <div className="rounded-lg border bg-white p-4">
              <p className="text-sm text-gray-500">Gain/Loss</p>
              <p className={`text-xl font-bold ${portfolio.total_gain_loss_cad >= 0 ? "text-green-600" : "text-red-600"}`}>
                ${portfolio.total_gain_loss_cad.toLocaleString()}
              </p>
            </div>
            <div className="rounded-lg border bg-white p-4">
              <p className="text-sm text-gray-500">ETF Allocation</p>
              <p className="text-xl font-bold">{portfolio.etf_allocation_pct.toFixed(1)}%</p>
            </div>
          </div>

          <div className="overflow-x-auto rounded-lg border bg-white">
            <table className="w-full text-left text-sm">
              <thead className="border-b bg-gray-50">
                <tr>
                  <th className="p-3">Symbol</th>
                  <th className="p-3">Exchange</th>
                  <th className="p-3">Qty</th>
                  <th className="p-3">Currency</th>
                  <th className="p-3">Book Value (CAD)</th>
                  <th className="p-3">Market Price</th>
                  <th className="p-3">Market Value</th>
                </tr>
              </thead>
              <tbody>
                {portfolio.holdings.map((h, i) => (
                  <tr key={i} className="border-b">
                    <td className="p-3 font-medium">
                      <a href={`/stocks/${h.symbol}`} className="text-blue-600 hover:underline">{h.symbol}</a>
                    </td>
                    <td className="p-3">{h.exchange}</td>
                    <td className="p-3">{h.quantity}</td>
                    <td className="p-3">{h.currency}</td>
                    <td className="p-3">${h.book_value_cad.toLocaleString()}</td>
                    <td className="p-3">${h.market_price.toFixed(2)}</td>
                    <td className="p-3">${h.market_value.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="rounded-lg border bg-white p-4">
            <h2 className="mb-2 font-semibold">Currency Exposure</h2>
            {Object.entries(portfolio.currency_exposure).map(([currency, value]) => (
              <div key={currency} className="flex justify-between text-sm">
                <span>{currency}</span>
                <span>${value.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

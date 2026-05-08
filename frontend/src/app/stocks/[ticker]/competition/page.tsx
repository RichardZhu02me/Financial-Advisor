"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { compareStocks, findCompetitors } from "@/lib/api";
import type { ComparisonReport } from "@/lib/types";

export default function CompetitionPage() {
  const { ticker } = useParams<{ ticker: string }>();
  const [competitors, setCompetitors] = useState<string[]>([]);
  const [selected, setSelected] = useState<string>("");
  const [report, setReport] = useState<ComparisonReport | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    findCompetitors(ticker, 5).then((data) => {
      setCompetitors(data.competitors || []);
      if (data.competitors?.length) setSelected(data.competitors[0]);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [ticker]);

  const handleCompare = async () => {
    if (!selected) return;
    const r = await compareStocks(ticker, selected);
    setReport(r);
  };

  if (loading) return <div className="py-20 text-center text-gray-400">Finding competitors...</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{ticker} — Competitors</h1>

      {competitors.length === 0 && (
        <p className="text-gray-500">No competitors found for {ticker}.</p>
      )}

      {competitors.length > 0 && (
        <div className="flex items-center gap-3">
          <select
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
            className="rounded border px-3 py-2 text-sm"
          >
            {competitors.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <button onClick={handleCompare} className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">
            Compare
          </button>
        </div>
      )}

      {report && (
        <div className="space-y-4">
          <div className="overflow-x-auto rounded-lg border bg-white">
            <table className="w-full text-left text-sm">
              <thead className="border-b bg-gray-50">
                <tr>
                  <th className="p-3">Metric</th>
                  <th className="p-3">{report.owned_ticker}</th>
                  <th className="p-3">{report.candidate_ticker}</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(report.metrics).map(([label, [owned, candidate]]) => (
                  <tr key={label} className="border-b">
                    <td className="p-3 font-medium">{label}</td>
                    <td className="p-3">{owned != null ? (typeof owned === "number" ? (owned > 100 ? owned.toLocaleString() : owned.toFixed(2)) : owned) : "N/A"}</td>
                    <td className="p-3">{candidate != null ? (typeof candidate === "number" ? (candidate > 100 ? candidate.toLocaleString() : candidate.toFixed(2)) : candidate) : "N/A"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {report.report && (
            <div className="rounded-lg border bg-white p-4">
              <pre className="whitespace-pre-wrap text-sm">{report.report}</pre>
            </div>
          )}

          {report.fee_impact && (
            <div className="rounded-lg border bg-yellow-50 p-3 text-sm text-yellow-900">
              {report.fee_impact}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

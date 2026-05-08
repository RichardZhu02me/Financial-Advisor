"use client";

import { useState } from "react";
import { searchTickers } from "@/lib/api";

export default function ScreenerPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    try {
      const data: any[] = await searchTickers(query);
      setResults(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Stock Screener</h1>

      <div className="flex gap-3">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSearch()}
          placeholder="Search by name or ticker..."
          className="flex-1 rounded border px-3 py-2 text-sm"
        />
        <button
          onClick={handleSearch}
          disabled={loading}
          className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
        >
          {loading ? "Searching..." : "Search"}
        </button>
      </div>

      <div className="space-y-2">
        {results.map((r, i) => (
          <a
            key={i}
            href={`/stocks/${r.symbol}`}
            className="flex items-center justify-between rounded-lg border bg-white p-3 hover:bg-gray-50"
          >
            <div>
              <span className="font-bold">{r.symbol}</span>
              <span className="ml-2 text-sm text-gray-500">{r.name}</span>
            </div>
            <span className="text-sm text-gray-400">{r.exchange}</span>
          </a>
        ))}
        {results.length === 0 && !loading && query && (
          <p className="text-sm text-gray-400">No results found for "{query}"</p>
        )}
      </div>
    </div>
  );
}

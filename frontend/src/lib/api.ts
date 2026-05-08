const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export async function getPortfolio() {
  return fetchJson<import("./types").PortfolioSummary>("/portfolio");
}

export async function importCsv(file: File): Promise<any> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/portfolio/import`, { method: "POST", body: form });
  return res.json();
}

export async function getStockOverview(ticker: string) {
  return fetchJson<import("./types").Fundamentals>(`/stocks/${ticker}`);
}

export async function getStockFundamentals(ticker: string): Promise<any> {
  return fetchJson(`/stocks/${ticker}/fundamentals`);
}

export async function getTechnical(ticker: string): Promise<any> {
  return fetchJson(`/stocks/${ticker}/technical`);
}

export async function getSentiment(ticker: string): Promise<any> {
  return fetchJson(`/stocks/${ticker}/sentiment`);
}

export async function getHistory(ticker: string, period = "1y"): Promise<any> {
  return fetchJson(`/stocks/${ticker}/history?period=${period}`);
}

export async function explainMetric(ticker: string, metric: string): Promise<any> {
  return fetchJson(`/stocks/${ticker}/explain/${metric}`);
}

export async function searchTickers(query: string): Promise<any[]> {
  return fetchJson(`/stocks/search?query=${encodeURIComponent(query)}`);
}

export async function getSignal(ticker: string) {
  return fetchJson<import("./types").SignalResult>(`/signals/${ticker}`);
}

export async function getWatchlistSignals(tickers: string[]) {
  return fetchJson<import("./types").SignalResult[]>(`/signals?tickers=${tickers.join(",")}`);
}

export async function compareStocks(owned: string, candidate: string) {
  return fetchJson<import("./types").ComparisonReport>(`/competition/${owned}/vs/${candidate}`);
}

export async function findCompetitors(ticker: string, limit = 5): Promise<any> {
  return fetchJson(`/competition/${ticker}/competitors?limit=${limit}`);
}

export async function askAssistant(prompt: string) {
  return fetchJson<import("./types").LLMResponse>("/assistant/ask", {
    method: "POST",
    body: JSON.stringify({ prompt }),
  });
}

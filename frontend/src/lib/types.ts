export interface PortfolioHolding {
  account_name: string;
  account_type: string;
  symbol: string;
  exchange: string;
  quantity: number;
  currency: string;
  book_value_cad: number;
  market_value: number;
  market_value_currency: string;
  market_price: number;
}

export interface PortfolioSummary {
  total_book_value_cad: number;
  total_market_value_cad: number;
  total_gain_loss_cad: number;
  gain_loss_percent: number;
  holdings: PortfolioHolding[];
  currency_exposure: Record<string, number>;
  etf_allocation_pct: number;
}

export interface Fundamentals {
  ticker: string;
  currency: string;
  exchange: string;
  pe_ratio: number | null;
  forward_pe: number | null;
  eps: number | null;
  eps_growth_yoy: number | null;
  revenue: number | null;
  revenue_growth_yoy: number | null;
  market_cap: number | null;
  debt_to_equity: number | null;
  roe: number | null;
  profit_margin: number | null;
  dividend_yield: number | null;
  pb_ratio: number | null;
  ps_ratio: number | null;
  sector: string | null;
  industry: string | null;
  description: string | null;
  beta: number | null;
}

export interface SignalResult {
  ticker: string;
  signal: "STRONG_BUY" | "BUY" | "HOLD" | "SELL" | "STRONG_SELL";
  confidence: number;
  score: number;
  reasons: string[];
}

export interface ComparisonReport {
  owned_ticker: string;
  candidate_ticker: string;
  winner: string;
  metrics: Record<string, [number | null, number | null]>;
  fee_impact: string | null;
  reasoning: string;
  report: string;
}

export interface LLMResponse {
  content: string;
  provider: string;
  sources: { title: string; url: string }[];
}

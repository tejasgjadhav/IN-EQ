// TypeScript mirror of the backend dashboard JSON contract (agents/dashboard.py)

export interface Series {
  labels: string[];
  values: (number | null)[];
}

export interface StatementBlock {
  periods: string[];
  rows: { label: string; values: (number | null)[] }[];
}

export interface Dashboard {
  meta: {
    query: string;
    ticker: string;
    company_name: string | null;
    generated_at: string;
    elapsed_seconds?: number;
    llm_mode: "claude" | "template";
    currency: string | null;
    warnings: string[];
  };
  company: {
    name: string | null;
    ticker: string;
    exchange: string | null;
    sector: string | null;
    industry: string | null;
    description: string | null;
    website: string | null;
    country: string | null;
    employees: number | null;
    market_cap: number | null;
    price: number | null;
    fifty_two_week_low: number | null;
    fifty_two_week_high: number | null;
    beta: number | null;
  };
  financial_statements: {
    income_statement: StatementBlock;
    balance_sheet: StatementBlock;
    cash_flow: StatementBlock;
  };
  ratios: Record<string, number | null>;
  charts: {
    revenue: Series;
    ebitda: Series;
    net_income: Series;
    price_history: Series;
  };
  macro: {
    country_iso2?: string;
    us_10y_yield?: number | null;
    note?: string;
    indicators?: {
      name: string;
      code: string;
      latest_value: number;
      latest_year: string;
      series: Series;
    }[];
  };
  news: {
    items?: { title: string; publisher: string | null; link: string | null; published_at: string | null }[];
    summary?: string;
    overall_sentiment?: "positive" | "neutral" | "negative";
    note?: string;
  };
  forecast: {
    assumptions?: Record<string, number | number[]>;
    base_revenue?: number | null;
    method_note?: string;
  };
  dcf: {
    status?: "ok" | "low_confidence" | "unavailable";
    enterprise_value?: number;
    net_debt?: number;
    equity_value?: number;
    shares_outstanding?: number;
    fair_value_per_share?: number;
    current_price?: number | null;
    upside_pct?: number | null;
    pv_explicit?: number;
    pv_terminal?: number;
    schedule?: { year: number; revenue: number; ebit: number; nopat: number; fcf: number; pv_fcf: number }[];
    sensitivity?: { wacc_values: number[]; tg_values: number[]; matrix: (number | null)[][] };
    note?: string;
  };
  relative_valuation: {
    peer_source?: string;
    peers?: PeerRow[];
    target?: PeerRow;
    peer_medians?: Record<string, number | null>;
    implied_prices?: Record<string, number>;
    note?: string;
  };
  risk: {
    overall?: "Low" | "Medium" | "High";
    factors?: { category: string; level: "Low" | "Medium" | "High"; comment: string }[];
    narrative?: string;
  };
  recommendation: {
    rating?: "Buy" | "Hold" | "Sell";
    target_price?: number | null;
    upside_pct?: number | null;
    blend?: { dcf_weight: number; relative_weight: number } | null;
    thesis?: string;
    key_drivers?: string[];
    key_risks?: string[];
  };
  qa: {
    score?: number;
    passed?: boolean;
    checks?: { name: string; status: "pass" | "warn" | "fail"; detail: string }[];
  };
  sources: { name: string; url: string; used_for?: string; status: string; note?: string }[];
}

export interface PeerRow {
  ticker: string;
  name: string | null;
  market_cap: number | null;
  pe: number | null;
  ev_ebitda: number | null;
  ev_sales: number | null;
  pb: number | null;
}

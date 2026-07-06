// Currency-aware formatting: INR uses ₹ + Cr, everything else $-style B/M.

const SYMBOLS: Record<string, string> = { USD: "$", INR: "₹", EUR: "€", GBP: "£", JPY: "¥" };

export function sym(currency: string | null | undefined): string {
  return SYMBOLS[currency ?? ""] ?? (currency ? currency + " " : "");
}

/** Large monetary amounts (market cap, revenue). */
export function money(v: number | null | undefined, currency?: string | null): string {
  if (v == null) return "—";
  const s = sym(currency);
  const abs = Math.abs(v);
  if (currency === "INR") {
    if (abs >= 1e7) return `${s}${(v / 1e7).toLocaleString("en-IN", { maximumFractionDigits: 0 })} Cr`;
    return `${s}${v.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
  }
  if (abs >= 1e12) return `${s}${(v / 1e12).toFixed(2)}T`;
  if (abs >= 1e9) return `${s}${(v / 1e9).toFixed(2)}B`;
  if (abs >= 1e6) return `${s}${(v / 1e6).toFixed(1)}M`;
  return `${s}${v.toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
}

/** Per-share prices. */
export function price(v: number | null | undefined, currency?: string | null): string {
  if (v == null) return "—";
  return `${sym(currency)}${v.toLocaleString(currency === "INR" ? "en-IN" : "en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

export function pct(v: number | null | undefined, digits = 1): string {
  if (v == null) return "—";
  return `${v >= 0 ? "+" : ""}${(v * 100).toFixed(digits)}%`;
}

export function num(v: number | null | undefined, digits = 2): string {
  if (v == null) return "—";
  return v.toFixed(digits);
}

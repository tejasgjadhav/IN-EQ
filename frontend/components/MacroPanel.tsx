import Section from "./Section";
import type { Dashboard } from "@/lib/types";

export default function MacroPanel({ d }: { d: Dashboard }) {
  const m = d.macro;
  const inds = m.indicators ?? [];
  return (
    <Section title={`Macro Environment${m.country_iso2 ? ` — ${m.country_iso2}` : ""}`}>
      {inds.length === 0 ? (
        <p className="text-sm text-slate-500">{m.note || "No macro data available."}</p>
      ) : (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {inds.map((i) => (
            <div key={i.code} className="rounded-lg bg-slate-800/50 p-3">
              <p className="text-xs text-slate-500">{i.name}</p>
              <p className="mt-1 text-lg font-semibold text-slate-100">
                {i.latest_value}
                <span className="ml-2 text-xs font-normal text-slate-500">({i.latest_year})</span>
              </p>
            </div>
          ))}
          {m.us_10y_yield != null && (
            <div className="rounded-lg bg-slate-800/50 p-3">
              <p className="text-xs text-slate-500">US 10Y Treasury (FRED)</p>
              <p className="mt-1 text-lg font-semibold text-slate-100">{(m.us_10y_yield * 100).toFixed(2)}%</p>
            </div>
          )}
        </div>
      )}
    </Section>
  );
}

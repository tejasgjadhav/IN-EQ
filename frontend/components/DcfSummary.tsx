import Section from "./Section";
import { money, pct, price } from "@/lib/format";
import type { Dashboard } from "@/lib/types";

export default function DcfSummary({ d }: { d: Dashboard }) {
  const dcf = d.dcf;
  const cur = d.meta.currency;
  const a = d.forecast.assumptions as Record<string, number> | undefined;

  if (!dcf.status || dcf.status === "unavailable") {
    return (
      <Section title="DCF Valuation">
        <p className="text-sm text-slate-500">{dcf.note ?? "DCF unavailable."}</p>
      </Section>
    );
  }

  const headline: [string, string][] = [
    ["Fair Value / Share", price(dcf.fair_value_per_share, cur)],
    ["Current Price", price(dcf.current_price, cur)],
    ["Upside", pct(dcf.upside_pct)],
    ["Enterprise Value", money(dcf.enterprise_value, cur)],
    ["Net Debt", money(dcf.net_debt, cur)],
    ["WACC / Terminal g", a ? `${(a.wacc * 100).toFixed(1)}% / ${((a.terminal_growth as number) * 100).toFixed(1)}%` : "—"],
  ];

  return (
    <Section title="DCF Valuation" right={
      dcf.status === "low_confidence" ? (
        <span className="rounded bg-amber-500/15 px-2 py-1 text-xs text-amber-400">low confidence</span>
      ) : undefined
    }>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        {headline.map(([k, v]) => (
          <div key={k} className="rounded-lg bg-slate-800/50 p-3">
            <p className="text-xs text-slate-500">{k}</p>
            <p className="mt-1 text-sm font-medium text-slate-100">{v}</p>
          </div>
        ))}
      </div>

      {dcf.schedule && (
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-left text-xs text-slate-500">
                {["Year", "Revenue", "EBIT", "NOPAT", "FCF", "PV of FCF"].map((h) => (
                  <th key={h} className="py-2 pr-4 font-medium first:text-left [&:not(:first-child)]:text-right">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {dcf.schedule.map((row) => (
                <tr key={row.year} className="border-b border-slate-800/50">
                  <td className="py-2 pr-4 text-slate-300">Y{row.year}</td>
                  {[row.revenue, row.ebit, row.nopat, row.fcf, row.pv_fcf].map((v, i) => (
                    <td key={i} className="py-2 pr-4 text-right tabular-nums text-slate-200">{money(v, cur)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {dcf.sensitivity && (
        <div className="mt-4">
          <p className="mb-2 text-xs font-medium text-slate-400">
            Sensitivity — fair value across WACC (rows) × terminal growth (cols)
          </p>
          <div className="overflow-x-auto">
            <table className="text-xs">
              <thead>
                <tr>
                  <th className="p-2 text-slate-500">WACC \ g</th>
                  {dcf.sensitivity.tg_values.map((g) => (
                    <th key={g} className="p-2 text-right text-slate-500">{(g * 100).toFixed(2)}%</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {dcf.sensitivity.matrix.map((row, i) => (
                  <tr key={i}>
                    <td className="p-2 text-slate-500">{(dcf.sensitivity!.wacc_values[i] * 100).toFixed(1)}%</td>
                    {row.map((v, j) => {
                      const isCenter = i === 2 && j === 2;
                      return (
                        <td key={j} className={`p-2 text-right tabular-nums ${isCenter ? "rounded bg-sky-500/20 font-semibold text-sky-300" : "text-slate-300"}`}>
                          {v == null ? "—" : v.toFixed(0)}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      {dcf.note && <p className="mt-3 text-xs text-slate-500">{dcf.note}</p>}
    </Section>
  );
}

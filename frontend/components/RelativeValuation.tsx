import Section from "./Section";
import { money, num, price } from "@/lib/format";
import type { Dashboard, PeerRow } from "@/lib/types";

const MULTIPLES = [
  ["pe", "P/E"],
  ["ev_ebitda", "EV/EBITDA"],
  ["ev_sales", "EV/Sales"],
  ["pb", "P/B"],
] as const;

function Row({ p, cur, highlight }: { p: PeerRow; cur: string | null; highlight?: boolean }) {
  return (
    <tr className={`border-b border-slate-800/50 ${highlight ? "bg-sky-500/10" : ""}`}>
      <td className="py-2 pr-4 text-slate-200">{p.ticker}</td>
      <td className="py-2 pr-4 text-slate-400">{p.name ?? "—"}</td>
      <td className="py-2 pr-4 text-right tabular-nums text-slate-300">{money(p.market_cap, cur)}</td>
      {MULTIPLES.map(([k]) => (
        <td key={k} className="py-2 pr-4 text-right tabular-nums text-slate-300">{num(p[k], 1)}</td>
      ))}
    </tr>
  );
}

export default function RelativeValuation({ d }: { d: Dashboard }) {
  const rv = d.relative_valuation;
  const cur = d.meta.currency;
  const peers = rv.peers ?? [];

  return (
    <Section title="Relative Valuation & Peers">
      {peers.length === 0 ? (
        <p className="text-sm text-slate-500">{rv.note ?? "No peer data available."}</p>
      ) : (
        <>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-800 text-left text-xs text-slate-500">
                  <th className="py-2 pr-4 font-medium">Ticker</th>
                  <th className="py-2 pr-4 font-medium">Company</th>
                  <th className="py-2 pr-4 text-right font-medium">Mkt Cap</th>
                  {MULTIPLES.map(([, label]) => (
                    <th key={label} className="py-2 pr-4 text-right font-medium">{label}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rv.target && <Row p={rv.target} cur={cur} highlight />}
                {peers.map((p) => <Row key={p.ticker} p={p} cur={cur} />)}
                {rv.peer_medians && (
                  <tr className="border-t border-slate-700">
                    <td className="py-2 pr-4 font-medium text-slate-400" colSpan={3}>Peer Median</td>
                    {MULTIPLES.map(([k]) => (
                      <td key={k} className="py-2 pr-4 text-right font-semibold tabular-nums text-sky-300">
                        {num(rv.peer_medians?.[k], 1)}
                      </td>
                    ))}
                  </tr>
                )}
              </tbody>
            </table>
          </div>
          {rv.implied_prices && Object.keys(rv.implied_prices).length > 0 && (
            <div className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-4">
              {MULTIPLES.filter(([k]) => rv.implied_prices![k] != null).map(([k, label]) => (
                <div key={k} className="rounded-lg bg-slate-800/50 p-3">
                  <p className="text-xs text-slate-500">Implied via {label}</p>
                  <p className="mt-1 text-sm font-medium text-slate-100">{price(rv.implied_prices![k], cur)}</p>
                </div>
              ))}
            </div>
          )}
        </>
      )}
      {rv.note && peers.length > 0 && <p className="mt-3 text-xs text-slate-500">{rv.note}</p>}
    </Section>
  );
}

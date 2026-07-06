import { pct, price } from "@/lib/format";
import type { Dashboard } from "@/lib/types";

const COLORS: Record<string, string> = {
  Buy: "bg-emerald-500/15 text-emerald-400 border-emerald-500/40",
  Hold: "bg-amber-500/15 text-amber-400 border-amber-500/40",
  Sell: "bg-rose-500/15 text-rose-400 border-rose-500/40",
};

export default function RecommendationBanner({ d }: { d: Dashboard }) {
  const r = d.recommendation;
  const cur = d.meta.currency;
  if (!r.rating) return null;
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="flex flex-wrap items-center gap-4">
        <span className={`rounded-lg border px-4 py-2 text-xl font-bold ${COLORS[r.rating]}`}>
          {r.rating.toUpperCase()}
        </span>
        <div>
          <p className="text-xs text-slate-500">Target Price</p>
          <p className="text-lg font-semibold text-slate-100">{price(r.target_price, cur)}</p>
        </div>
        <div>
          <p className="text-xs text-slate-500">Upside</p>
          <p className={`text-lg font-semibold ${(r.upside_pct ?? 0) >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
            {pct(r.upside_pct)}
          </p>
        </div>
        {r.blend && (
          <p className="ml-auto text-xs text-slate-500">
            Blend: {Math.round(r.blend.dcf_weight * 100)}% DCF / {Math.round(r.blend.relative_weight * 100)}% peers
          </p>
        )}
      </div>
      {r.thesis && <p className="mt-4 text-sm leading-relaxed text-slate-300">{r.thesis}</p>}
      {(r.key_drivers?.length || r.key_risks?.length) ? (
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {r.key_drivers && r.key_drivers.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-emerald-400">Drivers</p>
              <ul className="mt-1 list-inside list-disc text-sm text-slate-400">
                {r.key_drivers.map((k) => <li key={k}>{k}</li>)}
              </ul>
            </div>
          )}
          {r.key_risks && r.key_risks.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-rose-400">Risks</p>
              <ul className="mt-1 list-inside list-disc text-sm text-slate-400">
                {r.key_risks.map((k) => <li key={k}>{k}</li>)}
              </ul>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}

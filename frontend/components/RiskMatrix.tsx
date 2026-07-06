import Section from "./Section";
import type { Dashboard } from "@/lib/types";

const LEVEL_STYLE: Record<string, string> = {
  Low: "bg-emerald-500/15 text-emerald-400",
  Medium: "bg-amber-500/15 text-amber-400",
  High: "bg-rose-500/15 text-rose-400",
};

export default function RiskMatrix({ d }: { d: Dashboard }) {
  const r = d.risk;
  if (!r.overall) return null;
  return (
    <Section
      title="Risk Assessment"
      right={<span className={`rounded px-3 py-1 text-sm font-semibold ${LEVEL_STYLE[r.overall]}`}>{r.overall}</span>}
    >
      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        {(r.factors ?? []).map((f) => (
          <div key={f.category} className="rounded-lg bg-slate-800/50 p-3">
            <div className="flex items-center justify-between">
              <p className="text-xs font-medium text-slate-400">{f.category}</p>
              <span className={`rounded px-2 py-0.5 text-xs ${LEVEL_STYLE[f.level]}`}>{f.level}</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">{f.comment}</p>
          </div>
        ))}
      </div>
      {r.narrative && <p className="mt-4 text-sm leading-relaxed text-slate-300">{r.narrative}</p>}
    </Section>
  );
}

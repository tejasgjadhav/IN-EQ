import Section from "./Section";
import type { Dashboard } from "@/lib/types";

export default function QaSources({ d }: { d: Dashboard }) {
  const qa = d.qa;
  const nonPass = (qa.checks ?? []).filter((c) => c.status !== "pass");
  return (
    <Section
      title="Sources & QA"
      right={
        qa.score != null ? (
          <span className={`rounded px-3 py-1 text-xs font-medium ${
            qa.passed ? "bg-emerald-500/15 text-emerald-400" : "bg-rose-500/15 text-rose-400"
          }`}>
            QA {qa.score}/100
          </span>
        ) : undefined
      }
    >
      <div className="flex flex-wrap gap-2">
        {d.sources.map((s, i) => (
          <a key={i} href={s.url} target="_blank" rel="noopener noreferrer"
             title={`${s.used_for ?? ""}${s.note ? ` — ${s.note}` : ""}`}
             className={`rounded-full border px-3 py-1 text-xs ${
               s.status === "ok"
                 ? "border-slate-700 text-slate-300 hover:border-sky-500"
                 : "border-slate-800 text-slate-600 line-through"
             }`}>
            {s.name}
          </a>
        ))}
      </div>
      {nonPass.length > 0 && (
        <ul className="mt-4 space-y-1">
          {nonPass.map((c) => (
            <li key={c.name} className="text-xs text-slate-500">
              <span className={c.status === "fail" ? "text-rose-400" : "text-amber-400"}>
                {c.status.toUpperCase()}
              </span>{" "}
              {c.name}: {c.detail}
            </li>
          ))}
        </ul>
      )}
      <p className="mt-4 text-xs text-slate-600">
        Automated research for educational purposes — not investment advice.
      </p>
    </Section>
  );
}

import Section from "./Section";
import type { Dashboard } from "@/lib/types";

const SENTIMENT_STYLE: Record<string, string> = {
  positive: "bg-emerald-500/15 text-emerald-400",
  neutral: "bg-slate-500/15 text-slate-400",
  negative: "bg-rose-500/15 text-rose-400",
};

export default function NewsList({ d }: { d: Dashboard }) {
  const n = d.news;
  const items = n.items ?? [];
  return (
    <Section
      title="Latest News"
      right={
        n.overall_sentiment ? (
          <span className={`rounded px-3 py-1 text-xs font-medium ${SENTIMENT_STYLE[n.overall_sentiment]}`}>
            {n.overall_sentiment}
          </span>
        ) : undefined
      }
    >
      {n.summary && <p className="mb-4 text-sm leading-relaxed text-slate-300">{n.summary}</p>}
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">No recent headlines.</p>
      ) : (
        <ul className="space-y-2">
          {items.map((item, i) => (
            <li key={i} className="rounded-lg bg-slate-800/40 p-3">
              {item.link ? (
                <a href={item.link} target="_blank" rel="noopener noreferrer"
                   className="text-sm text-slate-200 hover:text-sky-400">
                  {item.title}
                </a>
              ) : (
                <span className="text-sm text-slate-200">{item.title}</span>
              )}
              <p className="mt-1 text-xs text-slate-500">
                {item.publisher ?? "Unknown"}{item.published_at ? ` · ${String(item.published_at).slice(0, 10)}` : ""}
              </p>
            </li>
          ))}
        </ul>
      )}
    </Section>
  );
}

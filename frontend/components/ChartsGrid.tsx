"use client";
import dynamic from "next/dynamic";
import Section from "./Section";
import type { Dashboard } from "@/lib/types";

const LineChart = dynamic(() => import("./charts/LineChart"), { ssr: false });
const BarChart = dynamic(() => import("./charts/BarChart"), { ssr: false });

export default function ChartsGrid({ d }: { d: Dashboard }) {
  const { revenue, ebitda, net_income, price_history } = d.charts;
  const panels = [
    { title: "Revenue", node: <BarChart series={revenue} color="#38bdf8" /> , has: revenue.values.some(Boolean) },
    { title: "EBITDA", node: <BarChart series={ebitda} color="#a78bfa" />, has: ebitda.values.some(Boolean) },
    { title: "Net Income", node: <BarChart series={net_income} color="#34d399" />, has: net_income.values.some(Boolean) },
    { title: "Price (5Y)", node: <LineChart series={price_history} />, has: price_history.values.some(Boolean) },
  ];
  return (
    <Section title="Charts">
      <div className="grid gap-4 md:grid-cols-2">
        {panels.map((p) => (
          <div key={p.title} className="rounded-lg bg-slate-800/40 p-3">
            <p className="mb-2 text-xs font-medium text-slate-400">{p.title}</p>
            <div className="h-48">
              {p.has ? p.node : <p className="pt-16 text-center text-sm text-slate-600">No data</p>}
            </div>
          </div>
        ))}
      </div>
    </Section>
  );
}

"use client";
import { useState } from "react";
import Section from "./Section";
import { money } from "@/lib/format";
import type { Dashboard, StatementBlock } from "@/lib/types";

const TABS = [
  ["income_statement", "Income Statement"],
  ["balance_sheet", "Balance Sheet"],
  ["cash_flow", "Cash Flow"],
] as const;

export default function StatementsTable({ d }: { d: Dashboard }) {
  const [tab, setTab] = useState<(typeof TABS)[number][0]>("income_statement");
  const block: StatementBlock = d.financial_statements[tab];
  const cur = d.meta.currency;

  return (
    <Section
      title="Financial Statements"
      right={
        <div className="flex gap-1">
          {TABS.map(([key, label]) => (
            <button
              key={key}
              onClick={() => setTab(key)}
              className={`rounded-md px-3 py-1 text-xs ${
                tab === key ? "bg-sky-600 text-white" : "bg-slate-800 text-slate-400 hover:text-slate-200"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      }
    >
      {block.periods.length === 0 ? (
        <p className="text-sm text-slate-500">No statement data available.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-left text-xs text-slate-500">
                <th className="py-2 pr-4 font-medium">Line Item</th>
                {block.periods.map((p) => (
                  <th key={p} className="py-2 pr-4 text-right font-medium">{p}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {block.rows.map((r) => (
                <tr key={r.label} className="border-b border-slate-800/50">
                  <td className="py-2 pr-4 text-slate-300">{r.label}</td>
                  {r.values.map((v, i) => (
                    <td key={i} className="py-2 pr-4 text-right tabular-nums text-slate-200">
                      {money(v, cur)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Section>
  );
}

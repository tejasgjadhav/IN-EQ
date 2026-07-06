import Section from "./Section";
import { money, num, price } from "@/lib/format";
import type { Dashboard } from "@/lib/types";

export default function CompanyOverview({ d }: { d: Dashboard }) {
  const c = d.company;
  const cur = d.meta.currency;
  const stats: [string, string][] = [
    ["Price", price(c.price, cur)],
    ["Market Cap", money(c.market_cap, cur)],
    ["52W Range", `${price(c.fifty_two_week_low, cur)} – ${price(c.fifty_two_week_high, cur)}`],
    ["Beta", num(c.beta)],
    ["Sector", c.sector ?? "—"],
    ["Industry", c.industry ?? "—"],
    ["Exchange", c.exchange ?? "—"],
    ["Employees", c.employees ? c.employees.toLocaleString() : "—"],
  ];
  return (
    <Section title="Company Overview">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {stats.map(([k, v]) => (
          <div key={k} className="rounded-lg bg-slate-800/50 p-3">
            <p className="text-xs text-slate-500">{k}</p>
            <p className="mt-1 text-sm font-medium text-slate-100">{v}</p>
          </div>
        ))}
      </div>
      {c.description && (
        <p className="mt-4 line-clamp-4 text-sm leading-relaxed text-slate-400">{c.description}</p>
      )}
    </Section>
  );
}

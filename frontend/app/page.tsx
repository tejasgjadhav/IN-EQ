"use client";
import { useState } from "react";
import { fetchResearch } from "@/lib/api";
import type { Dashboard } from "@/lib/types";
import SearchBar from "@/components/SearchBar";
import LoadingStages from "@/components/LoadingStages";
import CompanyOverview from "@/components/CompanyOverview";
import RecommendationBanner from "@/components/RecommendationBanner";
import ChartsGrid from "@/components/ChartsGrid";
import StatementsTable from "@/components/StatementsTable";
import DcfSummary from "@/components/DcfSummary";
import RelativeValuation from "@/components/RelativeValuation";
import RiskMatrix from "@/components/RiskMatrix";
import MacroPanel from "@/components/MacroPanel";
import NewsList from "@/components/NewsList";
import QaSources from "@/components/QaSources";

export default function Home() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run(query: string) {
    setBusy(true);
    setError(null);
    setData(null);
    try {
      setData(await fetchResearch(query));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">
          IN-EQ <span className="font-normal text-slate-500">— Institutional Equity Research AI</span>
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Enter a company; a multi-agent pipeline fetches data, runs a DCF, compares peers and issues a rating.
        </p>
      </header>

      <SearchBar onSearch={run} busy={busy} />

      {error && (
        <div className="mt-6 rounded-lg border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {busy && <LoadingStages />}

      {data && (
        <div className="mt-8 space-y-6">
          <div className="flex items-baseline justify-between">
            <h2 className="text-xl font-semibold text-slate-100">
              {data.company.name ?? data.meta.ticker}
              <span className="ml-2 text-sm font-normal text-slate-500">{data.meta.ticker}</span>
            </h2>
            <p className="text-xs text-slate-600">
              {data.meta.llm_mode === "claude" ? "Claude-assisted" : "Template mode"}
              {data.meta.elapsed_seconds != null ? ` · ${data.meta.elapsed_seconds}s` : ""}
            </p>
          </div>

          {data.meta.warnings.length > 0 && (
            <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-300">
              {data.meta.warnings.map((w) => <p key={w}>{w}</p>)}
            </div>
          )}

          <RecommendationBanner d={data} />
          <CompanyOverview d={data} />
          <ChartsGrid d={data} />
          <StatementsTable d={data} />
          <DcfSummary d={data} />
          <RelativeValuation d={data} />
          <RiskMatrix d={data} />
          <MacroPanel d={data} />
          <NewsList d={data} />
          <QaSources d={data} />
        </div>
      )}

      {!data && !busy && !error && (
        <p className="mt-16 text-center text-sm text-slate-600">
          Try <button className="text-sky-500 hover:underline" onClick={() => run("AAPL")}>AAPL</button>,{" "}
          <button className="text-sky-500 hover:underline" onClick={() => run("Microsoft")}>Microsoft</button> or{" "}
          <button className="text-sky-500 hover:underline" onClick={() => run("RELIANCE.NS")}>RELIANCE.NS</button>
        </p>
      )}
    </main>
  );
}

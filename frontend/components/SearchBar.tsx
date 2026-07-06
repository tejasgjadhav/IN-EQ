"use client";
import { useState } from "react";

export default function SearchBar({
  onSearch,
  busy,
}: {
  onSearch: (q: string) => void;
  busy: boolean;
}) {
  const [q, setQ] = useState("");
  return (
    <form
      className="flex gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        if (q.trim() && !busy) onSearch(q.trim());
      }}
    >
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Company name or ticker — e.g. Apple, AAPL, RELIANCE.NS"
        className="flex-1 rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-slate-100 placeholder-slate-500 outline-none focus:border-sky-500"
        disabled={busy}
      />
      <button
        type="submit"
        disabled={busy || !q.trim()}
        className="rounded-lg bg-sky-600 px-6 py-3 font-medium text-white transition hover:bg-sky-500 disabled:opacity-40"
      >
        {busy ? "Researching…" : "Research"}
      </button>
    </form>
  );
}

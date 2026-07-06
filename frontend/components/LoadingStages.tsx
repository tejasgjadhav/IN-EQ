"use client";
import { useEffect, useState } from "react";

const STAGES = [
  "Resolving ticker…",
  "Fetching financial statements…",
  "Pulling macro indicators…",
  "Scanning news flow…",
  "Building 5-year forecast…",
  "Running DCF valuation…",
  "Comparing peer multiples…",
  "Scoring risk factors…",
  "Writing recommendation…",
  "Running QA checks…",
];

export default function LoadingStages() {
  const [stage, setStage] = useState(0);
  const [secs, setSecs] = useState(0);

  useEffect(() => {
    const t = setInterval(() => {
      setSecs((s) => s + 1);
      setStage((s) => Math.min(Math.floor((secs + 1) / 4), STAGES.length - 1));
    }, 1000);
    return () => clearInterval(t);
  }, [secs]);

  return (
    <div className="flex flex-col items-center gap-4 py-24">
      <div className="h-10 w-10 animate-spin rounded-full border-2 border-slate-700 border-t-sky-400" />
      <p className="text-slate-300">{STAGES[stage]}</p>
      <p className="text-xs text-slate-500">
        {secs}s elapsed — a full research run takes 20–60 seconds
      </p>
    </div>
  );
}

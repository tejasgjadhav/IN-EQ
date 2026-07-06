"use client";
import "chart.js/auto";
import { Bar } from "react-chartjs-2";
import type { Series } from "@/lib/types";

export default function BarChart({ series, color = "#38bdf8" }: { series: Series; color?: string }) {
  return (
    <Bar
      data={{
        labels: series.labels,
        datasets: [{ data: series.values, backgroundColor: color + "cc", borderRadius: 4 }],
      }}
      options={{
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: "#64748b" }, grid: { display: false } },
          y: { ticks: { color: "#64748b" }, grid: { color: "#1e293b" } },
        },
      }}
    />
  );
}

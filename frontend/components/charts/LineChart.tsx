"use client";
import "chart.js/auto";
import { Line } from "react-chartjs-2";
import type { Series } from "@/lib/types";

export default function LineChart({ series, color = "#38bdf8" }: { series: Series; color?: string }) {
  return (
    <Line
      data={{
        labels: series.labels,
        datasets: [{
          data: series.values,
          borderColor: color,
          backgroundColor: color + "22",
          fill: true,
          pointRadius: 0,
          borderWidth: 2,
          tension: 0.3,
        }],
      }}
      options={{
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: "#64748b", maxTicksLimit: 8 }, grid: { display: false } },
          y: { ticks: { color: "#64748b" }, grid: { color: "#1e293b" } },
        },
      }}
    />
  );
}

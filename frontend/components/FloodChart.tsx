"use client";

import React from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from "recharts";
import { Detection } from "@/lib/api";

interface FloodChartProps {
  data: Detection[];
  thresholdWarning?: number;
  thresholdDanger?: number;
}

export function FloodChart({
  data,
  thresholdWarning = 30,
  thresholdDanger = 60,
}: FloodChartProps) {
  const chartData = data
    .slice()
    .reverse()
    .map((d) => ({
      timestamp: new Date(d.timestamp).toLocaleTimeString("id-ID", {
        hour: "2-digit",
        minute: "2-digit",
      }),
      level: d.flood_level,
      status: d.status,
      fullTime: d.timestamp,
    }));

  return (
    <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-6 backdrop-blur-sm">
      <h3 className="text-lg font-semibold text-slate-200 mb-4">
        📈 Grafik Ketinggian Air (24 Jam Terakhir)
      </h3>

      <div className="h-80 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis
              dataKey="timestamp"
              stroke="#94a3b8"
              style={{ fontSize: "12px" }}
            />
            <YAxis stroke="#94a3b8" style={{ fontSize: "12px" }} />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                border: "1px solid #475569",
                borderRadius: "8px",
              }}
              labelStyle={{ color: "#e2e8f0" }}
            />
            <Legend />

            <ReferenceLine
              y={thresholdWarning}
              stroke="#eab308"
              strokeDasharray="5 5"
              label={{
                value: `Siaga: ${thresholdWarning}%`,
                position: "right",
                fill: "#eab308",
                fontSize: 12,
              }}
            />
            <ReferenceLine
              y={thresholdDanger}
              stroke="#ef4444"
              strokeDasharray="5 5"
              label={{
                value: `Bahaya: ${thresholdDanger}%`,
                position: "right",
                fill: "#ef4444",
                fontSize: 12,
              }}
            />

            <Line
              type="monotone"
              dataKey="level"
              stroke="#3b82f6"
              dot={false}
              strokeWidth={2}
              name="Level Air (%)"
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-4 grid grid-cols-3 gap-4 text-xs">
        <div className="bg-slate-800/50 rounded p-3">
          <p className="text-slate-400">Max</p>
          <p className="text-lg font-bold text-blue-400">
            {chartData.length > 0 ? Math.max(...chartData.map((d) => d.level)).toFixed(1) : "0.0"}%
          </p>
        </div>
        <div className="bg-slate-800/50 rounded p-3">
          <p className="text-slate-400">Rata-rata</p>
          <p className="text-lg font-bold text-slate-300">
            {chartData.length > 0
              ? (chartData.reduce((sum, d) => sum + d.level, 0) / chartData.length).toFixed(1)
              : "0.0"}%
          </p>
        </div>
        <div className="bg-slate-800/50 rounded p-3">
          <p className="text-slate-400">Min</p>
          <p className="text-lg font-bold text-green-400">
            {chartData.length > 0 ? Math.min(...chartData.map((d) => d.level)).toFixed(1) : "0.0"}%
          </p>
        </div>
      </div>
    </div>
  );
}

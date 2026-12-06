"use client";

import React from "react";

interface StatusCardProps {
  status: string;
  floodLevel: number;
  timestamp?: string;
  thresholdWarning?: number;
  thresholdDanger?: number;
}

export function StatusCard({
  status,
  floodLevel,
  timestamp,
  thresholdWarning = 30,
  thresholdDanger = 60,
}: StatusCardProps) {
  const getStatusColor = (s: string) => {
    switch (s) {
      case "BANJIR":
        return { bg: "bg-red-500/10", border: "border-red-500/50", text: "text-red-500", badge: "bg-red-500" };
      case "SIAGA":
        return { bg: "bg-yellow-500/10", border: "border-yellow-500/50", text: "text-yellow-500", badge: "bg-yellow-500" };
      default:
        return { bg: "bg-green-500/10", border: "border-green-500/50", text: "text-green-500", badge: "bg-green-500" };
    }
  };

  const colors = getStatusColor(status);
  const progressPercent = Math.min(100, (floodLevel / 100) * 100);

  return (
    <div
      className={`${colors.bg} border ${colors.border} rounded-xl p-6 backdrop-blur-sm`}
    >
      <div className="flex items-start justify-between mb-4">
        <div>
          <p className="text-sm font-medium text-slate-400 mb-1">Status Banjir</p>
          <div className="flex items-center space-x-3">
            <div className={`${colors.badge} h-4 w-4 rounded-full animate-pulse`}></div>
            <p className={`text-3xl font-bold ${colors.text}`}>{status}</p>
          </div>
        </div>
        {timestamp && (
          <p className="text-xs text-slate-500">
            {new Date(timestamp).toLocaleTimeString()}
          </p>
        )}
      </div>

      <div className="space-y-3">
        <div>
          <div className="flex justify-between mb-2">
            <span className="text-sm font-medium text-slate-300">Level Ketinggian Air</span>
            <span className={`text-lg font-bold ${colors.text}`}>{floodLevel.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-slate-700/50 rounded-full h-2 overflow-hidden">
            <div
              className={`h-full ${
                status === "BANJIR"
                  ? "bg-gradient-to-r from-red-500 to-red-600"
                  : status === "SIAGA"
                  ? "bg-gradient-to-r from-yellow-500 to-yellow-600"
                  : "bg-gradient-to-r from-green-500 to-green-600"
              } transition-all duration-300`}
              style={{ width: `${progressPercent}%` }}
            ></div>
          </div>
          <div className="flex justify-between text-xs text-slate-500 mt-2">
            <span>Siaga: {thresholdWarning}%</span>
            <span>Bahaya: {thresholdDanger}%</span>
          </div>
        </div>
      </div>

      <div className="mt-4 p-3 bg-slate-800/50 rounded-lg border border-slate-700/50">
        <p className="text-xs text-slate-400">
          {status === "BANJIR" && "⚠️ Level banjir KRITIS! Evakuasi segera!"}
          {status === "SIAGA" && "🟡 Waspada! Level air meningkat. Pantau terus."}
          {status === "AMAN" && "✅ Situasi normal. Pantau lanjut untuk perubahan mendadak."}
        </p>
      </div>
    </div>
  );
}

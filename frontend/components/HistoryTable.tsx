"use client";

import React from "react";
import { Detection } from "@/lib/api";

interface HistoryTableProps {
  data: Detection[];
}

export function HistoryTable({ data }: HistoryTableProps) {
  return (
    <div className="bg-slate-900/50 border border-slate-800 rounded-xl overflow-hidden backdrop-blur-sm">
      <div className="px-6 py-4 border-b border-slate-800">
        <h3 className="text-lg font-semibold text-slate-200">📋 Riwayat Deteksi</h3>
        <p className="text-xs text-slate-500 mt-1">{data.length} deteksi tercatat</p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-800 bg-slate-800/50">
              <th className="px-6 py-3 text-left text-slate-400 font-medium">Waktu</th>
              <th className="px-6 py-3 text-left text-slate-400 font-medium">Status</th>
              <th className="px-6 py-3 text-right text-slate-400 font-medium">Level (%)</th>
              <th className="px-6 py-3 text-right text-slate-400 font-medium">Confidence</th>
              <th className="px-6 py-3 text-left text-slate-400 font-medium">Objek</th>
            </tr>
          </thead>
          <tbody>
            {data.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-6 py-8 text-center text-slate-500">
                  Tidak ada data deteksi
                </td>
              </tr>
            ) : (
              data.map((d, idx) => (
                <tr
                  key={idx}
                  className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors"
                >
                  <td className="px-6 py-4 text-slate-300">
                    {new Date(d.timestamp).toLocaleString("id-ID", {
                      year: "numeric",
                      month: "2-digit",
                      day: "2-digit",
                      hour: "2-digit",
                      minute: "2-digit",
                      second: "2-digit",
                    })}
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-semibold ${
                        d.status === "BANJIR"
                          ? "bg-red-500/20 text-red-400"
                          : d.status === "SIAGA"
                          ? "bg-yellow-500/20 text-yellow-400"
                          : "bg-green-500/20 text-green-400"
                      }`}
                    >
                      {d.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right font-mono text-slate-300">
                    {d.flood_level.toFixed(1)}
                  </td>
                  <td className="px-6 py-4 text-right text-slate-400">
                    {(d.confidence * 100).toFixed(0)}%
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-500">
                    {d.objects_detected
                      ? JSON.parse(d.objects_detected)
                          .map((o: any) => o.label)
                          .join(", ")
                      : "-"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

"use client";

import React from "react";
import { LiveStatus } from "@/lib/api";

interface VideoStreamProps {
  src: string | null;
  cameraName: string;
  status?: LiveStatus | null;
}

export function VideoStream({ src, cameraName, status }: VideoStreamProps) {
  const statusText = status?.status || "MENGHUBUNGKAN";
  const level = status?.flood_level ?? 0;
  const online = src && status?.status && status.status !== "connecting" && !status?.error;

  const statusColor =
    statusText === "BANJIR"
      ? "bg-red-500/90"
      : statusText === "SIAGA"
      ? "bg-yellow-500/90"
      : statusText === "AMAN"
      ? "bg-green-500/90"
      : "bg-slate-600/90";

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
      <div className="flex items-center justify-between px-4 py-3 bg-slate-800/80 border-b border-slate-700">
        <div className="flex items-center space-x-2">
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
          </span>
          <span className="text-sm font-semibold text-slate-200">
            LIVE CCTV: {cameraName}
          </span>
        </div>
        <span className="text-xs text-slate-400 bg-slate-700/60 px-2 py-0.5 rounded">
          Real-time Stream
        </span>
      </div>

      <div className="relative aspect-video flex items-center justify-center bg-black">
        {online ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={src!}
            alt={`CCTV ${cameraName}`}
            className="w-full h-full object-contain"
          />
        ) : (
          <div className="flex flex-col items-center justify-center text-slate-500 space-y-2">
            <svg
              className="animate-spin h-8 w-8 text-blue-500"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <p className="text-sm">
              {status?.error ? "Stream offline — mencoba menyambung ulang..." : "Menghubungkan ke CCTV..."}
            </p>
          </div>
        )}

        {online && (
          <div className="absolute top-3 left-3 flex items-center gap-2">
            <span className={`${statusColor} text-white text-xs font-bold px-3 py-1 rounded-full backdrop-blur-sm`}>
              {statusText} • {Number(level).toFixed(0)}%
            </span>
          </div>
        )}
      </div>

      <div className="p-3 bg-slate-900 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
        <div>
          Confidence:{" "}
          <span className="text-slate-200 font-medium">
            {status?.confidence ? `${(status.confidence * 100).toFixed(1)}%` : "-"}
          </span>
        </div>
        <div>
          Objek:{" "}
          <span className="text-slate-200 font-medium">
            {status?.objects?.length || 0} terdeteksi
          </span>
        </div>
        <div>
          Update:{" "}
          <span className="text-slate-200 font-medium">
            {status?.timestamp ? new Date(status.timestamp).toLocaleTimeString() : "-"}
          </span>
        </div>
      </div>
    </div>
  );
}

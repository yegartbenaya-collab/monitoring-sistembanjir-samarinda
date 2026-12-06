"use client";

import React, { useRef, useEffect } from "react";
import { WSPayload } from "@/lib/api";

interface VideoStreamProps {
  payload: WSPayload | null;
  cameraName: string;
}

export function VideoStream({ payload, cameraName }: VideoStreamProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!canvasRef.current || !payload?.frame) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const img = new Image();
    img.src = `data:image/jpeg;base64,${payload.frame}`;
    img.onload = () => {
      canvas.width = img.width;
      canvas.height = img.height;
      ctx.drawImage(img, 0, 0);

      // Status indicator overlay on top-left of video
      ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
      ctx.fillRect(10, 10, 180, 45);

      const statusColor =
        payload.status === "BANJIR"
          ? "#ef4444"
          : payload.status === "SIAGA"
          ? "#eab308"
          : "#22c55e";

      ctx.fillStyle = statusColor;
      ctx.beginPath();
      ctx.arc(25, 32, 6, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 14px sans-serif";
      ctx.fillText(`${payload.status} (${payload.flood_level}%)`, 40, 36);
    };
  }, [payload]);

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
          YOLOv8 AI Overlay
        </span>
      </div>

      <div className="relative aspect-video flex items-center justify-center bg-black">
        {payload?.frame ? (
          <canvas
            ref={canvasRef}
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
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              ></path>
            </svg>
            <p className="text-sm">Menghubungkan ke CCTV stream Samarinda...</p>
          </div>
        )}
      </div>

      <div className="p-3 bg-slate-900 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
        <div>
          Confidence:{" "}
          <span className="text-slate-200 font-medium">
            {payload?.confidence ? `${(payload.confidence * 100).toFixed(1)}%` : "-"}
          </span>
        </div>
        <div>
          Objek:{" "}
          <span className="text-slate-200 font-medium">
            {payload?.objects?.length || 0} terdeteksi
          </span>
        </div>
        <div>
          Update:{" "}
          <span className="text-slate-200 font-medium">
            {payload?.timestamp ? new Date(payload.timestamp).toLocaleTimeString() : "-"}
          </span>
        </div>
      </div>
    </div>
  );
}

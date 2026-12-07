"use client";

import React, { useEffect, useRef } from "react";
import Hls from "hls.js";
import { LiveStatus } from "@/lib/api";

interface VideoStreamProps {
  streamUrl: string | null;
  cameraName: string;
  status?: LiveStatus | null;
}

export function VideoStream({ streamUrl, cameraName, status }: VideoStreamProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Pasang HLS (langsung dari server CCTV, halus)
  useEffect(() => {
    const video = videoRef.current;
    if (!video || !streamUrl) return;

    let hls: Hls | null = null;

    if (Hls.isSupported()) {
      hls = new Hls({
        lowLatencyMode: true,
        liveSyncDurationCount: 2,
        maxBufferLength: 4,
        backBufferLength: 4,
      });
      hls.loadSource(streamUrl);
      hls.attachMedia(video);
      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        video.play().catch(() => {});
      });
      hls.on(Hls.Events.ERROR, (_e, data) => {
        if (data.fatal) {
          // coba pulihkan
          if (data.type === Hls.ErrorTypes.NETWORK_ERROR) hls?.startLoad();
          else if (data.type === Hls.ErrorTypes.MEDIA_ERROR) hls?.recoverMediaError();
        }
      });
    } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
      video.src = streamUrl;
      video.play().catch(() => {});
    }

    return () => {
      if (hls) hls.destroy();
      if (video) video.removeAttribute("src");
    };
  }, [streamUrl]);

  // Gambar mask air di canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const fw = status?.frame_w || 960;
    const fh = status?.frame_h || 540;
    if (canvas.width !== fw) canvas.width = fw;
    if (canvas.height !== fh) canvas.height = fh;

    ctx.clearRect(0, 0, fw, fh);

    const polys = status?.water_polygons || [];
    if (polys.length > 0) {
      const isDanger = status?.status === "BANJIR";
      const isWarning = status?.status === "SIAGA";
      ctx.fillStyle = isDanger
        ? "rgba(239,68,68,0.45)"
        : isWarning
        ? "rgba(234,179,8,0.40)"
        : "rgba(59,130,246,0.35)";
      ctx.strokeStyle = isDanger
        ? "rgba(239,68,68,0.9)"
        : isWarning
        ? "rgba(234,179,8,0.9)"
        : "rgba(59,130,246,0.9)";
      ctx.lineWidth = 2;

      for (const poly of polys) {
        if (!poly || poly.length < 3) continue;
        ctx.beginPath();
        ctx.moveTo(poly[0][0], poly[0][1]);
        for (let i = 1; i < poly.length; i++) ctx.lineTo(poly[i][0], poly[i][1]);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
    }

    // Gambar kotak OBJEK nyata (mobil/orang/dll) — hijau, beda dari air (biru).
    const objects = status?.objects || [];
    if (objects.length > 0) {
      ctx.font = "bold 12px ui-sans-serif, system-ui, sans-serif";
      ctx.lineWidth = 2;
      for (const ob of objects) {
        if (!ob?.bbox || ob.bbox.length < 4) continue;
        const x1 = ob.bbox[0];
        const y1 = ob.bbox[1];
        const bw = ob.bbox[2] - x1;
        const bh = ob.bbox[3] - y1;
        if (bw < 5 || bh < 5) continue;
        ctx.strokeStyle = "rgba(74,222,128,0.95)";
        ctx.strokeRect(x1, y1, bw, bh);
        const label = `${ob.label} ${Number(ob.confidence).toFixed(2)}`;
        const tw = ctx.measureText(label).width;
        ctx.fillStyle = "rgba(74,222,128,0.92)";
        ctx.fillRect(x1, Math.max(0, y1 - 16), tw + 6, 16);
        ctx.fillStyle = "#04130a";
        ctx.fillText(label, x1 + 3, Math.max(11, y1 - 4));
      }
    }
  }, [status]);

  const statusText = status?.status || "MENGHUBUNGKAN";
  const level = status?.flood_level ?? 0;
  const badge =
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
          HLS • AI Overlay
        </span>
      </div>

      <div className="relative aspect-video bg-black">
        <video
          ref={videoRef}
          className="w-full h-full object-contain"
          muted
          playsInline
          autoPlay
          controls={false}
        />
        <canvas
          ref={canvasRef}
          className="absolute inset-0 w-full h-full pointer-events-none"
        />
        {status?.status && status.status !== "connecting" && !status?.error && (
          <div className="absolute top-3 left-3">
            <span className={`${badge} text-white text-xs font-bold px-3 py-1 rounded-full backdrop-blur-sm`}>
              {statusText} • {Number(level).toFixed(0)}%
            </span>
          </div>
        )}
        {status?.error && (
          <div className="absolute inset-0 flex items-center justify-center text-slate-400 text-sm">
            Stream offline — mencoba menyambung ulang...
          </div>
        )}
      </div>

      <div className="p-3 bg-slate-900 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
        <div>
          Level air:{" "}
          <span className="text-slate-200 font-medium">
            {status?.flood_level != null ? `${status.flood_level.toFixed(1)}%` : "-"}
          </span>
        </div>
        <div>
          Area air:{" "}
          <span className="text-slate-200 font-medium">
            {status?.water_polygons?.length || 0} region
          </span>
        </div>
        <div>
          Objek:{" "}
          <span className="text-green-400 font-medium">
            {status?.objects?.length || 0}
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

"use client";

import React, { useEffect, useState, useRef, useCallback } from "react";
import { VideoStream } from "@/components/VideoStream";
import { CameraSelector } from "@/components/CameraSelector";
import { StatusCard } from "@/components/StatusCard";
import { FloodChart } from "@/components/FloodChart";
import { HistoryTable } from "@/components/HistoryTable";
import { floodAPI, LiveStatus, Detection, CameraInfo } from "@/lib/api";

export default function Dashboard() {
  const [backendUrl, setBackendUrl] = useState("");
  const [cameras, setCameras] = useState<CameraInfo[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [payload, setPayload] = useState<LiveStatus | null>(null);
  const [history, setHistory] = useState<Detection[]>([]);
  const [booting, setBooting] = useState(true);
  const selectedRef = useRef("");

  const cameraName =
    cameras.find((c) => c.id === selectedId)?.name ||
    payload?.camera_name ||
    "Memuat...";

  // Init: config + daftar kamera
  useEffect(() => {
    (async () => {
      const cfg = await floodAPI.getConfig();
      setBackendUrl(cfg.backend_url || "");
      const cams = await floodAPI.getCameras();
      setCameras(cams);
      const def =
        cams.find((c) => c.name.toLowerCase().startsWith("jembatan mahakam")) ||
        cams[0];
      if (def) {
        setSelectedId(def.id);
        selectedRef.current = def.id;
      }
      setBooting(false);
    })();
  }, []);

  // Saat kamera dipilih: suruh backend ganti + muat riwayat
  const handleSelect = useCallback(async (id: string) => {
    setSelectedId(id);
    selectedRef.current = id;
    setPayload(null);
    setHistory([]);
    await floodAPI.selectCamera(id);
    const hist = await floodAPI.getHistory(id, 24);
    setHistory(hist);
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    handleSelect(selectedId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedId]);

  // Polling status (1 detik)
  useEffect(() => {
    let stopped = false;
    const tick = async () => {
      const data = await floodAPI.getLive();
      if (stopped || !data) return;
      // hanya terapkan bila status milik kamera yang dipilih
      if (data.camera_id && data.camera_id !== selectedRef.current) return;
      setPayload(data);
      if (data.timestamp) {
        setHistory((prev) => {
          if (prev.length > 0 && prev[0].timestamp === data.timestamp) return prev;
          return [
            {
              id: 0,
              timestamp: data.timestamp!,
              camera_id: data.camera_id || selectedRef.current,
              flood_level: data.flood_level ?? 0,
              status: data.status || "AMAN",
              confidence: data.confidence ?? 0,
              objects_detected: JSON.stringify(data.objects || []),
            },
            ...prev.slice(0, 99),
          ];
        });
      }
    };
    const timer = setInterval(tick, 1000);
    tick();
    return () => {
      stopped = true;
      clearInterval(timer);
    };
  }, []);

  const videoSrc = selectedId
    ? `${backendUrl}/api/video?c=${encodeURIComponent(selectedId)}`
    : null;

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      <header className="sticky top-0 z-50 border-b border-slate-800/50 bg-slate-950/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-lg">🌊</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">Flood Monitoring</h1>
                <p className="text-xs text-slate-400">Multi-CCTV Real-time — Samarinda</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm text-slate-400">Status</p>
              <div className="flex items-center space-x-2 mt-1">
                <span className="relative flex h-2.5 w-2.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-green-500"></span>
                </span>
                <span className="text-sm font-medium text-green-400">
                  {booting ? "Loading..." : "Online"}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-4">
          <CameraSelector
            cameras={cameras}
            value={selectedId}
            onChange={handleSelect}
            loading={booting}
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <VideoStream
              key={selectedId}
              src={videoSrc}
              cameraName={cameraName}
              status={payload}
            />
          </div>

          <div>
            {payload && payload.status ? (
              <StatusCard
                status={payload.status}
                floodLevel={payload.flood_level ?? 0}
                timestamp={payload.timestamp}
                thresholdWarning={30}
                thresholdDanger={60}
              />
            ) : (
              <div className="bg-slate-900/40 border border-slate-800 rounded-xl p-6 text-slate-500 text-sm">
                Menunggu data deteksi dari kamera...
              </div>
            )}
          </div>
        </div>

        <FloodChart data={history} thresholdWarning={30} thresholdDanger={60} />
        <HistoryTable data={history} />
      </main>

      <footer className="border-t border-slate-800/50 bg-slate-950/50 mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center text-xs text-slate-500">
          <p>
            Flood Monitoring System v2.0 | Multi-CCTV Samarinda | Real-time Detection
          </p>
        </div>
      </footer>
    </div>
  );
}

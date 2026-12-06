"use client";

import React, { useEffect, useState, useRef } from "react";
import { VideoStream } from "@/components/VideoStream";
import { StatusCard } from "@/components/StatusCard";
import { FloodChart } from "@/components/FloodChart";
import { HistoryTable } from "@/components/HistoryTable";
import { floodAPI, WSPayload, Detection } from "@/lib/api";

export default function Dashboard() {
  const [payload, setPayload] = useState<WSPayload | null>(null);
  const [history, setHistory] = useState<Detection[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [cameraName, setCameraName] = useState("Jembatan Mahakam Samarinda");
  const wsRef = useRef<WebSocket | null>(null);

  const CAMERA_ID = "jembatan-mahakam";

  useEffect(() => {
    const initDashboard = async () => {
      setLoading(true);
      try {
        await floodAPI.getStatus();
        const historyData = await floodAPI.getHistory(CAMERA_ID, 24);
        setHistory(historyData);

        const statsData = await floodAPI.getStats(CAMERA_ID, 24);
        setStats(statsData);
      } catch (error) {
        console.error("Error fetching initial data:", error);
      }
      setLoading(false);
    };

    initDashboard();

    const connectWebSocket = () => {
      try {
        wsRef.current = floodAPI.connectWebSocket(
          CAMERA_ID,
          (data: WSPayload) => {
            setPayload(data);
            setCameraName(data.camera_name);

            setHistory((prev) => {
              const newHistory = [
                {
                  id: 0,
                  timestamp: data.timestamp,
                  camera_id: data.camera_id,
                  flood_level: data.flood_level,
                  status: data.status,
                  confidence: data.confidence,
                  objects_detected: JSON.stringify(data.objects),
                },
                ...prev.slice(0, 99),
              ];
              return newHistory;
            });
          },
          (error: Event) => {
            console.error("WebSocket error:", error);
            setTimeout(connectWebSocket, 3000);
          }
        );
      } catch (error) {
        console.error("Failed to connect WebSocket:", error);
        setTimeout(connectWebSocket, 3000);
      }
    };

    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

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
                <p className="text-xs text-slate-400">Real-time CCTV Monitoring - Samarinda</p>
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
                  {loading ? "Loading..." : "Online"}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <VideoStream payload={payload} cameraName={cameraName} />
          </div>

          <div>
            {payload && (
              <StatusCard
                status={payload.status}
                floodLevel={payload.flood_level}
                timestamp={payload.timestamp}
                thresholdWarning={30}
                thresholdDanger={60}
              />
            )}
          </div>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-80 bg-slate-900/30 border border-slate-800 rounded-xl">
            <div className="text-center space-y-3">
              <div className="animate-spin inline-block">
                <svg
                  className="h-12 w-12 text-blue-500"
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
              </div>
              <p className="text-slate-400">Loading dashboard data...</p>
            </div>
          </div>
        ) : (
          <>
            <FloodChart data={history} thresholdWarning={30} thresholdDanger={60} />
            <HistoryTable data={history} />
          </>
        )}
      </main>

      <footer className="border-t border-slate-800/50 bg-slate-950/50 mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center text-xs text-slate-500">
          <p>
            Flood Monitoring System v1.0 | Samarinda CCTV Integration | Real-time Detection
            with YOLOv8 AI
          </p>
        </div>
      </footer>
    </div>
  );
}

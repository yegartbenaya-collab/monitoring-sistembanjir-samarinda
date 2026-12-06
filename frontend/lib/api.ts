const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Detection {
  id: number;
  timestamp: string;
  camera_id: string;
  flood_level: number;
  status: string;
  confidence: number;
  objects_detected?: string;
}

export interface Camera {
  id: string;
  name: string;
  stream_url: string;
  is_active: boolean;
  threshold_warning: number;
  threshold_danger: number;
  created_at: string;
}

export interface WSPayload {
  timestamp: string;
  camera_id: string;
  camera_name: string;
  flood_level: number;
  status: string;
  confidence: number;
  objects: Array<{
    label: string;
    confidence: number;
    bbox: number[];
  }>;
  frame: string;
}

export const floodAPI = {
  async getStatus() {
    const res = await fetch(`${API_BASE}/api/status`);
    return res.json();
  },

  async getLive(): Promise<WSPayload | null> {
    try {
      const res = await fetch(`${API_BASE}/api/live`, { cache: "no-store" });
      if (!res.ok) return null;
      return res.json();
    } catch {
      return null;
    }
  },

  async getCameras(): Promise<Camera[]> {
    const res = await fetch(`${API_BASE}/api/cameras`);
    return res.json();
  },

  async getLatestDetection(cameraId: string): Promise<Detection> {
    const res = await fetch(
      `${API_BASE}/api/detections/latest?camera_id=${cameraId}`
    );
    return res.json();
  },

  async getHistory(
    cameraId: string,
    hours: number = 24
  ): Promise<Detection[]> {
    const res = await fetch(
      `${API_BASE}/api/detections/history?camera_id=${cameraId}&hours=${hours}`
    );
    return res.json();
  },

  async getStats(cameraId: string, hours: number = 24) {
    const res = await fetch(
      `${API_BASE}/api/detections/stats?camera_id=${cameraId}&hours=${hours}`
    );
    return res.json();
  },

  connectWebSocket(
    cameraId: string,
    onMessage: (data: WSPayload) => void,
    onError: (error: Event) => void
  ) {
    const rawWs =
      process.env.NEXT_PUBLIC_WS_URL ||
      process.env.NEXT_PUBLIC_API_URL ||
      "localhost:8000";
    const cleanHost = rawWs.replace(/^https?:\/\//, "").replace(/^wss?:\/\//, "").replace(/\/+$/, "");
    const wsProtocol = window.location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = `${wsProtocol}://${cleanHost}/ws/stream/${cameraId}`;

    const ws = new WebSocket(wsUrl);
    ws.onmessage = (event) => onMessage(JSON.parse(event.data));
    ws.onerror = onError;
    return ws;
  },
};

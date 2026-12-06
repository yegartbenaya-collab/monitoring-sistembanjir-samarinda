export interface Detection {
  id: number;
  timestamp: string;
  camera_id: string;
  flood_level: number;
  status: string;
  confidence: number;
  objects_detected?: string;
}

export interface CameraInfo {
  id: string;
  name: string;
  category: string;
  stream_url?: string;
}

export interface LiveStatus {
  timestamp?: string;
  camera_id?: string;
  camera_name?: string;
  flood_level?: number;
  status?: string;
  confidence?: number;
  frame_w?: number;
  frame_h?: number;
  water_polygons?: number[][][];
  objects?: Array<{
    label: string;
    confidence: number;
    bbox: number[];
  }>;
  error?: string;
}

async function getJSON<T>(url: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

export const floodAPI = {
  async getConfig(): Promise<{ backend_url: string }> {
    return getJSON("/api/config", { backend_url: "" });
  },

  async getCameras(): Promise<CameraInfo[]> {
    return getJSON<CameraInfo[]>("/api/cameras", []);
  },

  async getActive(): Promise<{ id?: string; name?: string } | null> {
    return getJSON("/api/cameras/active", {});
  },

  async selectCamera(cameraId: string): Promise<boolean> {
    try {
      const res = await fetch(`/api/select?camera_id=${encodeURIComponent(cameraId)}`, {
        method: "POST",
        cache: "no-store",
      });
      return res.ok;
    } catch {
      return false;
    }
  },

  async getLive(): Promise<LiveStatus | null> {
    return getJSON<LiveStatus | null>("/api/live", null);
  },

  async getHistory(cameraId: string, hours: number = 24): Promise<Detection[]> {
    return getJSON<Detection[]>(
      `/api/detections/history?camera_id=${encodeURIComponent(cameraId)}&hours=${hours}`,
      []
    );
  },

  async getStats(cameraId: string, hours: number = 24) {
    return getJSON(
      `/api/detections/stats?camera_id=${encodeURIComponent(cameraId)}&hours=${hours}`,
      {}
    );
  },
};

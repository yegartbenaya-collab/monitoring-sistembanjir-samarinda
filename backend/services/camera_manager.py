import threading
import time
import json
import os
from datetime import datetime
from collections import deque

import cv2
import numpy as np

from config import settings
from services.detector import FloodDetector
from models.database import SessionLocal
from services.database_service import DatabaseService


class CameraManager:
    def __init__(self):
        self.cameras = []
        self.by_id = {}
        self.active_id = None
        self.detector = FloodDetector(
            model_name=settings.YOLO_MODEL,
            use_yolo=settings.USE_YOLO,
            object_conf=settings.OBJECT_CONF,
        )

        self._thread = None
        self._stop = threading.Event()
        self._lock = threading.Lock()

        self.latest_jpeg = None
        self.status = {}
        self._last_detect = 0.0
        self._last_obj_detect = 0.0
        self._last_db = 0.0
        self._level_hist = deque(maxlen=6)
        self._obj_mask = None      # cache mask objek (mobil/orang) untuk dikurangi dari air
        self._objects = []         # cache daftar objek terakhir

        self._load_cameras()

    # ---------- data ----------
    def _load_cameras(self):
        path = settings.CAMERAS_FILE
        try:
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    self.cameras = json.load(f)
        except Exception as e:
            print(f"⚠️ Gagal load cameras: {e}")
            self.cameras = []

        if not self.cameras and settings.DEFAULT_CAMERA_URL:
            self.cameras = [{
                "id": settings.DEFAULT_CAMERA_ID or "default",
                "name": settings.DEFAULT_CAMERA_NAME,
                "category": "Lainnya",
                "stream_url": settings.DEFAULT_CAMERA_URL,
            }]
        self.by_id = {c["id"]: c for c in self.cameras}

    def list_cameras(self):
        return [{
            "id": c["id"],
            "name": c["name"],
            "category": c.get("category", ""),
            "stream_url": c.get("stream_url", ""),
        } for c in self.cameras]

    def get_active(self):
        return self.by_id.get(self.active_id)

    def reload(self):
        self._load_cameras()
        if self.active_id not in self.by_id:
            self.start_default()
        return len(self.cameras)

    # ---------- kontrol ----------
    def start_default(self):
        if not self.cameras:
            print("❌ Tidak ada kamera di registry.")
            return
        default = None
        for c in self.cameras:
            if c["name"].lower().startswith("jembatan mahakam"):
                default = c["id"]
                break
        if default is None:
            for c in self.cameras:
                if "jembatan mahakam" in c["name"].lower():
                    default = c["id"]
                    break
        self.select(default or self.cameras[0]["id"])

    def select(self, camera_id: str) -> bool:
        if camera_id not in self.by_id:
            return False
        if camera_id == self.active_id and self._thread and self._thread.is_alive():
            return True
        self._stop_active()
        self.active_id = camera_id
        self._stop = threading.Event()
        self._level_hist.clear()
        self._obj_mask = None
        self._objects = []
        self._last_obj_detect = 0.0
        self._thread = threading.Thread(target=self._run, args=(self.by_id[camera_id],), daemon=True)
        self._thread.start()
        print(f"🎥 Kamera aktif: {self.by_id[camera_id]['name']}")
        return True

    def _stop_active(self):
        self._stop.set()
        t = self._thread
        if t and t.is_alive():
            t.join(timeout=3)
        self._thread = None
        with self._lock:
            self.latest_jpeg = None
            self.status = {}

    # ---------- helpers ----------
    def _annotate(self, frame, polys, objects, status, level):
        color = (0, 0, 255) if status == "BANJIR" else (0, 200, 255) if status == "SIAGA" else (40, 200, 40)

        # 1) Gambar objek nyata (mobil/orang/dll) — kotak hijau thin + label.
        #    Ini bukti AI tahu mana OBJEK (hijau) vs mana AIR (biru).
        for ob in objects or []:
            x1, y1, x2, y2 = [int(v) for v in ob["bbox"]]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (60, 230, 60), 2)
            label = f'{ob["label"]} {ob["confidence"]:.2f}'
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.rectangle(frame, (x1, y1 - th - 6), (x1 + tw + 4, y1), (60, 230, 60), -1)
            cv2.putText(frame, label, (x1 + 2, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)

        # 2) Mask air semi-transparan (biru) menutupi HANYA area genangan.
        overlay = frame.copy()
        for poly in polys:
            pts = np.array(poly, np.int32).reshape(-1, 1, 2)
            cv2.fillPoly(overlay, [pts], (255, 120, 0))  # biru-oranye (BGR)
            cv2.polylines(frame, [pts], True, color, 2)
        cv2.addWeighted(overlay, 0.35, frame, 0.65, 0, frame)

        cv2.rectangle(frame, (8, 8), (250, 46), (0, 0, 0), -1)
        cv2.putText(frame, f"{status}  {level:.0f}%", (16, 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        return frame

    @staticmethod
    def _encode(frame):
        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, settings.JPEG_QUALITY])
        return buf.tobytes() if ok else None

    def _save_db(self, cam, level, status, conf, objects=None):
        try:
            db = SessionLocal()
            try:
                DatabaseService.create_detection(
                    db=db, camera_id=cam["id"],
                    flood_level=round(level, 2), status=status,
                    confidence=round(conf, 3),
                    objects_detected=json.dumps(objects or []),
                )
            finally:
                db.close()
        except Exception as e:
            print(f"⚠️ DB save error: {e}")

    # ---------- thread utama ----------
    def _run(self, cam):
        url = cam["stream_url"]
        cap = None
        W, H = settings.STREAM_WIDTH, settings.STREAM_HEIGHT
        print(f"▶️ Stream mulai: {cam['name']}")
        while not self._stop.is_set():
            loop_start = time.time()
            if cap is None:
                cap = cv2.VideoCapture(url)
                if not cap.isOpened():
                    with self._lock:
                        self.status = {"error": "stream offline",
                                       "camera_id": cam["id"], "camera_name": cam["name"]}
                    time.sleep(3)
                    cap = None
                    continue

            ret, frame = cap.read()
            if not ret:
                cap.release()
                cap = None
                time.sleep(2)
                continue

            now = time.time()
            small = None
            if now - self._last_obj_detect >= settings.OBJECT_DETECT_INTERVAL or small is None:
                # --- Deteksi OBJEK (YOLO) tiap ~2 dtk: mobil/orang/dll ---
                small = cv2.resize(frame, (W, H))
                boxes, obj_mask = self.detector.detect_objects(small)
                self._obj_mask = obj_mask
                self._objects = boxes
                self._last_obj_detect = now

            if now - self._last_detect >= settings.DETECT_INTERVAL:
                self._last_detect = now
                if small is None:
                    small = cv2.resize(frame, (W, H))
                # Air dihitung dengan MENGELUARKAN area objek (self._obj_mask).
                level, polys = self.detector.estimate_water_mask(small, self._obj_mask)

                self._level_hist.append(level)
                slevel = sum(self._level_hist) / len(self._level_hist)
                status = self.detector.get_status(
                    slevel, settings.THRESHOLD_WARNING, settings.THRESHOLD_DANGER)

                with self._lock:
                    self.status = {
                        "timestamp": datetime.utcnow().isoformat(),
                        "camera_id": cam["id"],
                        "camera_name": cam["name"],
                        "flood_level": round(slevel, 2),
                        "status": status,
                        "confidence": 0.65,
                        "frame_w": W,
                        "frame_h": H,
                        "water_polygons": polys,
                        "objects": self._objects,
                    }
                    annotated = self._annotate(small.copy(), polys, self._objects, status, slevel)
                    jpeg = self._encode(annotated)
                    if jpeg:
                        self.latest_jpeg = jpeg

                if now - self._last_db >= settings.DB_INTERVAL:
                    self._last_db = now
                    self._save_db(cam, slevel, status, 0.65, self._objects)

            dt = time.time() - loop_start
            time.sleep(max(0.0, (1.0 / 10.0) - dt))

        if cap:
            cap.release()
        print(f"⏹️ Stream berhenti: {cam['name']}")

    def get_jpeg(self):
        with self._lock:
            return self.latest_jpeg

    def get_status(self):
        with self._lock:
            return dict(self.status)


# singleton
manager = CameraManager()

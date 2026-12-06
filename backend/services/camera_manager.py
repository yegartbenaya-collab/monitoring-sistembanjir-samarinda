import threading
import time
import json
import os
from datetime import datetime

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
        self.detector = FloodDetector(model_name=settings.YOLO_MODEL, use_yolo=settings.USE_YOLO)

        self._thread = None
        self._stop = threading.Event()
        self._lock = threading.Lock()

        self.latest_jpeg = None
        self.status = {}
        self._last_detect = 0.0
        self._last_db = 0.0
        self._last_objs = []
        self._last_status = "AMAN"
        self._last_level = 0.0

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
        return [{"id": c["id"], "name": c["name"], "category": c.get("category", "")}
                for c in self.cameras]

    def get_active(self):
        return self.by_id.get(self.active_id)

    def reload(self):
        """Muat ulang daftar kamera dari file tanpa restart."""
        self._load_cameras()
        if self.active_id not in self.by_id:
            self.start_default()
        return len(self.cameras)

    # ---------- kontrol ----------
    def start_default(self):
        if not self.cameras:
            print("❌ Tidak ada kamera di registry.")
            return
        # pilih Jembatan Mahakam bila ada, kalau tidak kamera pertama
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
    def _annotate(self, frame, objs, status, level):
        color = (0, 0, 255) if status == "BANJIR" else (0, 200, 255) if status == "SIAGA" else (0, 200, 0)
        for obj in objs:
            bbox = obj.get("bbox", [])
            if len(bbox) == 4:
                x1, y1, x2, y2 = [int(v) for v in bbox]
                c = (255, 0, 0) if obj.get("label") == "water" else (0, 165, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), c, 2)
        # panel status
        cv2.rectangle(frame, (8, 8), (250, 46), (0, 0, 0), -1)
        cv2.putText(frame, f"{status}  {level:.0f}%", (16, 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        return frame

    @staticmethod
    def _encode(frame):
        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, settings.JPEG_QUALITY])
        return buf.tobytes() if ok else None

    def _save_db(self, cam, level, status, conf, objs):
        try:
            db = SessionLocal()
            try:
                DatabaseService.create_detection(
                    db=db, camera_id=cam["id"],
                    flood_level=round(level, 2), status=status,
                    confidence=round(conf, 3), objects_detected=json.dumps(objs),
                )
            finally:
                db.close()
        except Exception as e:
            print(f"⚠️ DB save error: {e}")

    # ---------- thread utama ----------
    def _run(self, cam):
        url = cam["stream_url"]
        cap = None
        print(f"▶️ Stream mulai: {cam['name']}")
        while not self._stop.is_set():
            loop_start = time.time()
            if cap is None:
                cap = cv2.VideoCapture(url)
                if not cap.isOpened():
                    with self._lock:
                        self.status = {"error": "stream offline", "camera_id": cam["id"], "camera_name": cam["name"]}
                    time.sleep(3)
                    cap = None
                    continue

            ret, frame = cap.read()
            if not ret:
                cap.release()
                cap = None
                time.sleep(2)
                continue

            small = cv2.resize(frame, (settings.STREAM_WIDTH, settings.STREAM_HEIGHT))
            now = time.time()

            if now - self._last_detect >= settings.DETECT_INTERVAL:
                self._last_detect = now
                level, objs, conf = self.detector.detect_flood_fast(small)
                status = self.detector.get_status(
                    level, settings.THRESHOLD_WARNING, settings.THRESHOLD_DANGER)
                self._last_objs, self._last_status, self._last_level = objs, status, level

                with self._lock:
                    self.status = {
                        "timestamp": datetime.utcnow().isoformat(),
                        "camera_id": cam["id"],
                        "camera_name": cam["name"],
                        "flood_level": round(level, 2),
                        "status": status,
                        "confidence": round(conf, 3),
                        "objects": objs,
                    }

                if now - self._last_db >= settings.DB_INTERVAL:
                    self._last_db = now
                    self._save_db(cam, level, status, conf, objs)

            annotated = self._annotate(small.copy(), self._last_objs, self._last_status, self._last_level)
            jpeg = self._encode(annotated)
            if jpeg:
                with self._lock:
                    self.latest_jpeg = jpeg

            dt = time.time() - loop_start
            time.sleep(max(0.0, (1.0 / settings.STREAM_FPS) - dt))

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

import cv2
import numpy as np
from typing import Tuple, List, Dict
import os

try:
    from ultralytics import YOLO
    _YOLO_AVAILABLE = True
except Exception:
    YOLO = None
    _YOLO_AVAILABLE = False

class FloodDetector:
    # ID kelas COCO yang dianggap "objek" (bukan air): person, sepeda, mobil,
    # motor, bus, truk, perahu. Area ini dikeluarkan dari mask air.
    COCO_OBJECT_IDS = [0, 1, 2, 3, 5, 7, 8]

    def __init__(self, model_name: str = "yolov8n.pt", use_yolo: bool = False,
                 object_conf: float = 0.30):
        self.model = None
        self.model_name = model_name
        self.use_yolo = use_yolo
        self.object_conf = object_conf
        if use_yolo and _YOLO_AVAILABLE:
            try:
                model_path = model_name
                if not os.path.exists(model_path):
                    print(f"Downloading {model_name}...")
                self.model = YOLO(model_path)
                print("🤖 YOLOv8 loaded — objek (mobil/orang) akan dipisah dari air.")
            except Exception as e:
                print(f"⚠️ YOLO tidak bisa dimuat ({e}). Pakai mode OpenCV ringan.")
                self.model = None
        else:
            print("ℹ️ Mode deteksi cepat (OpenCV). YOLO opsional via USE_YOLO=true.")

        self.water_classes = ["water", "puddle", "flood", "rain"]
        self.object_classes = ["car", "person", "truck", "bus", "bicycle", "motorcycle", "boat"]

    def detect_objects(self, frame: np.ndarray):
        """Deteksi objek nyata (mobil/orang/dll) via YOLO.
        Return (list_boxes, obj_mask_full). obj_mask = area objek (untuk dikurangi dari air)."""
        if self.model is None:
            return [], None
        h, w = frame.shape[:2]
        try:
            res = self.model.predict(
                frame, imgsz=640, conf=self.object_conf,
                classes=self.COCO_OBJECT_IDS, verbose=False,
            )[0]
        except Exception as e:
            print(f"⚠️ YOLO predict gagal: {e}")
            return [], None

        boxes: List[Dict] = []
        obj_mask = np.zeros((h, w), np.uint8)
        if res is not None and res.boxes is not None:
            for b in res.boxes:
                xy = [float(v) for v in b.xyxy[0].tolist()]
                conf = float(b.conf)
                cid = int(b.cls)
                name = str(res.names.get(cid, cid))
                x1, y1, x2, y2 = (int(xy[0]), int(xy[1]), int(xy[2]), int(xy[3]))
                boxes.append({
                    "label": name,
                    "confidence": round(conf, 3),
                    "bbox": xy,
                })
                cv2.rectangle(obj_mask, (x1, y1), (x2, y2), 255, -1)
        if boxes:
            obj_mask = cv2.dilate(obj_mask, np.ones((11, 11), np.uint8))
        return boxes, obj_mask

    def analyze(self, frame: np.ndarray):
        """Deteksi objek + air. Return (level%, poligon_air, boxes_objek)."""
        boxes, obj_mask = self.detect_objects(frame)
        level, polys = self.estimate_water_mask(frame, obj_mask)
        return level, polys, boxes

    def estimate_water_mask(self, frame: np.ndarray, obj_mask: np.ndarray = None):
        """Deteksi area air di ROI bawah. Return (level%, list_poligon).
        Poligon: [[ [x,y], ... ], ...] dalam koordinat frame.
        obj_mask: area objek (full-frame) yang DIKELUARKAN dari air agar
        mobil/orang tidak salah dianggap genangan."""
        h, w = frame.shape[:2]
        roi_y = int(h * 0.42)
        roi = frame[roi_y:h, :]
        if roi.size == 0:
            return 0.0, []

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        # Air kelabu/reflektif: saturasi rendah TAPI tak terlalu gelap
        # (aspal malam yang gelap pekat sengaja dibuang lewat batas V bawah).
        m1 = cv2.inRange(hsv, (0, 0, 55), (180, 55, 185))
        # Air keruh/coklat (genangan berlumpur)
        m2 = cv2.inRange(hsv, (5, 55, 50), (40, 255, 185))
        color = cv2.bitwise_or(m1, m2)

        # Permukaan air sangat halus: ambang edge diperketat (aspal bertekstur
        # / bergaris marka punya Laplacian lebih tinggi → ikut dibuang).
        lap = cv2.Laplacian(gray, cv2.CV_64F)
        smooth = (np.abs(lap) < 9).astype(np.uint8) * 255

        mask = cv2.bitwise_and(color, smooth)

        k = max(5, (w // 90) | 1)
        kernel = np.ones((k, k), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        # Buang area objek nyata (mobil/orang/dll) supaya tidak dianggap air.
        if obj_mask is not None:
            obj_roi = obj_mask[roi_y:h, :]
            if obj_roi.shape[:2] == mask.shape[:2]:
                mask = cv2.bitwise_and(mask, cv2.bitwise_not(obj_roi))
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        roi_area = roi.shape[0] * roi.shape[1]
        min_area = max(400, roi_area * 0.03)
        H_roi, W_roi = roi.shape[:2]
        v_chan = hsv[:, :, 2]
        s_chan = hsv[:, :, 1]

        water_px = 0
        polys = []
        for cnt in contours:
            a = cv2.contourArea(cnt)
            if a < min_area:
                continue

            # Gate tambahan: cek statistik di DALAM kontur.
            # Buang kontur yang terlalu gelap (aspal/bayangan) atau terlalu
            # kecil & memanjang tipis (marka jalan).
            cmask = np.zeros((H_roi, W_roi), np.uint8)
            cv2.drawContours(cmask, [cnt], -1, 255, -1)
            npx = cv2.countNonZero(cmask)
            if npx < min_area:
                continue
            mean_v = cv2.mean(v_chan, cmask)[0]
            if mean_v < 50:            # terlalu gelap → bukan genangan
                continue
            x, y, cw, ch = cv2.boundingRect(cnt)
            if ch > 0 and (cw / float(ch)) > 6.0 and ch < H_roi * 0.15:
                continue               # pita tipis memanjang → marka/garis

            water_px += a
            peri = cv2.arcLength(cnt, True)
            ap = cv2.approxPolyDP(cnt, 0.008 * peri, True)
            if len(ap) < 3:
                continue
            poly = [[int(p[0][0]), int(p[0][1] + roi_y)] for p in ap]
            polys.append(poly)

        level = min(100.0, max(0.0, (water_px / roi_area) * 100)) if roi_area > 0 else 0.0
        return level, polys

    def detect_flood_fast(self, frame: np.ndarray) -> Tuple[float, List[Dict], float]:
        """Deteksi cepat pakai OpenCV (untuk streaming halus)."""
        level, regions = self._estimate_water_cv(frame)
        conf = float(np.mean([r["confidence"] for r in regions])) if regions else 0.0
        return level, regions, conf
        
    def _estimate_water_cv(self, frame: np.ndarray) -> Tuple[float, List[Dict]]:
        """
        Estimate water/puddle surface in lower 60% ROI using HSV + smoothness analysis
        (fallback when using standard COCO YOLO weights without custom water labels).
        """
        h, w = frame.shape[:2]
        roi_y = int(h * 0.4)
        roi = frame[roi_y:h, :]
        
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        # Detect reflective / muddy / dark water surfaces
        lower_water = np.array([10, 15, 25])
        upper_water = np.array([135, 160, 210])
        color_mask = cv2.inRange(hsv, lower_water, upper_water)
        
        # Smooth texture (water has low high-frequency edge variance)
        lap = np.abs(cv2.Laplacian(gray, cv2.CV_64F))
        smooth_mask = (lap < 12).astype(np.uint8) * 255
        
        combined = cv2.bitwise_and(color_mask, smooth_mask)
        kernel = np.ones((7, 7), np.uint8)
        combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel)
        combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        water_regions = []
        water_pixels = 0
        min_area = (h * w) * 0.015
        
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area >= min_area:
                x, y, cw, ch = cv2.boundingRect(cnt)
                water_pixels += int(area)
                water_regions.append({
                    "label": "water",
                    "confidence": 0.65,
                    "bbox": [float(x), float(y + roi_y), float(x + cw), float(y + roi_y + ch)]
                })
        
        roi_pixels = roi.shape[0] * roi.shape[1]
        level = min(100.0, max(0.0, (water_pixels / roi_pixels) * 100)) if roi_pixels > 0 else 0.0
        return level, water_regions

    def detect_flood(self, frame: np.ndarray) -> Tuple[float, List[Dict], float]:
        """
        Detect flood level & objects in frame.
        Returns: (flood_level %, objects, confidence)
        """
        h, w = frame.shape[:2]
        total_pixels = h * w
        
        # Mode ringan (tanpa YOLO): langsung pakai estimasi OpenCV
        if self.model is None:
            flood_level, water_regions = self._estimate_water_cv(frame)
            avg_confidence = float(np.mean([r["confidence"] for r in water_regions])) if water_regions else 0.0
            return flood_level, water_regions, avg_confidence
        
        results = self.model(frame, conf=0.3, verbose=False)
        
        water_pixels = 0
        has_custom_water_model = False
        objects_detected = []
        
        if results and len(results) > 0:
            result = results[0]
            names_lower = [str(n).lower() for n in result.names.values()]
            has_custom_water_model = any(wc in names_lower for wc in self.water_classes)
            
            if result.boxes is not None:
                for i, box in enumerate(result.boxes):
                    class_id = int(box.cls)
                    class_name = result.names[class_id]
                    conf = float(box.conf)
                    bbox = box.xyxy[0].tolist()
                    
                    if class_name.lower() in self.water_classes or "water" in class_name.lower():
                        if result.masks is not None and i < len(result.masks.data):
                            mask_area = cv2.countNonZero(result.masks.data[i].cpu().numpy().astype(np.uint8))
                            water_pixels += mask_area
                        else:
                            water_pixels += int((bbox[2] - bbox[0]) * (bbox[3] - bbox[1]))
                        objects_detected.append({
                            "label": "water",
                            "confidence": conf,
                            "bbox": bbox
                        })
                    elif class_name.lower() in self.object_classes:
                        objects_detected.append({
                            "label": class_name,
                            "confidence": conf,
                            "bbox": bbox
                        })
        
        if has_custom_water_model:
            flood_level = min(100.0, max(0.0, (water_pixels / total_pixels) * 100))
        else:
            flood_level, water_regions = self._estimate_water_cv(frame)
            objects_detected.extend(water_regions)
        
        avg_confidence = float(np.mean([obj["confidence"] for obj in objects_detected])) if objects_detected else 0.0
        
        return flood_level, objects_detected, avg_confidence
    
    def get_status(self, flood_level: float, threshold_warning: float = 30.0, threshold_danger: float = 60.0) -> str:
        """Determine status based on flood level"""
        if flood_level >= threshold_danger:
            return "BANJIR"
        elif flood_level >= threshold_warning:
            return "SIAGA"
        else:
            return "AMAN"

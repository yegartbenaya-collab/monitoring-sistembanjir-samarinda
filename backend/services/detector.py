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
    def __init__(self, model_name: str = "yolov8n.pt", use_yolo: bool = False):
        self.model = None
        if use_yolo and _YOLO_AVAILABLE:
            try:
                model_path = model_name
                if not os.path.exists(model_path):
                    print(f"Downloading {model_name}...")
                self.model = YOLO(model_path)
                print("🤖 YOLOv8 loaded.")
            except Exception as e:
                print(f"⚠️ YOLO tidak bisa dimuat ({e}). Pakai mode OpenCV ringan.")
                self.model = None
        else:
            print("ℹ️ Mode deteksi cepat (OpenCV). YOLO opsional via USE_YOLO=true.")

        self.water_classes = ["water", "puddle", "flood", "rain"]
        self.object_classes = ["car", "person", "truck", "bus", "bicycle", "motorcycle", "boat"]

    def estimate_water_mask(self, frame: np.ndarray):
        """Deteksi area air di ROI bawah. Return (level%, list_poligon).
        Poligon: [[ [x,y], ... ], ...] dalam koordinat frame."""
        h, w = frame.shape[:2]
        roi_y = int(h * 0.45)
        roi = frame[roi_y:h, :]
        if roi.size == 0:
            return 0.0, []

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        # air kelabu/gelap
        m1 = cv2.inRange(hsv, (0, 0, 20), (180, 90, 200))
        # air keruh/coklat
        m2 = cv2.inRange(hsv, (8, 60, 20), (45, 255, 180))
        color = cv2.bitwise_or(m1, m2)

        # permukaan air cenderung halus (edge rendah)
        lap = cv2.Laplacian(gray, cv2.CV_64F)
        smooth = (np.abs(lap) < 14).astype(np.uint8) * 255

        mask = cv2.bitwise_and(color, smooth)

        k = max(3, (w // 120) | 1)
        kernel = np.ones((k, k), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        roi_area = roi.shape[0] * roi.shape[1]
        min_area = max(200, roi_area * 0.015)

        water_px = 0
        polys = []
        for cnt in contours:
            a = cv2.contourArea(cnt)
            if a < min_area:
                continue
            water_px += a
            peri = cv2.arcLength(cnt, True)
            ap = cv2.approxPolyDP(cnt, 0.012 * peri, True)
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

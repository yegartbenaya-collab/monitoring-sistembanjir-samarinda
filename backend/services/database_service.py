from sqlalchemy.orm import Session
from models.database import Camera, Detection
from models.schemas import DetectionResponse
from datetime import datetime, timedelta
from typing import List, Optional

class DatabaseService:
    @staticmethod
    def create_camera(db: Session, camera_id: str, name: str, stream_url: str, threshold_warning: float = 30.0, threshold_danger: float = 60.0) -> Camera:
        db_camera = Camera(
            id=camera_id,
            name=name,
            stream_url=stream_url,
            threshold_warning=threshold_warning,
            threshold_danger=threshold_danger
        )
        db.add(db_camera)
        db.commit()
        db.refresh(db_camera)
        return db_camera
    
    @staticmethod
    def get_camera(db: Session, camera_id: str) -> Optional[Camera]:
        return db.query(Camera).filter(Camera.id == camera_id).first()
    
    @staticmethod
    def get_all_cameras(db: Session) -> List[Camera]:
        return db.query(Camera).filter(Camera.is_active == True).all()
    
    @staticmethod
    def create_detection(db: Session, camera_id: str, flood_level: float, status: str, confidence: float, objects_detected: str) -> Detection:
        db_detection = Detection(
            camera_id=camera_id,
            flood_level=flood_level,
            status=status,
            confidence=confidence,
            objects_detected=objects_detected,
            timestamp=datetime.utcnow()
        )
        db.add(db_detection)
        db.commit()
        db.refresh(db_detection)
        return db_detection
    
    @staticmethod
    def get_latest_detection(db: Session, camera_id: str) -> Optional[Detection]:
        return db.query(Detection).filter(Detection.camera_id == camera_id).order_by(Detection.timestamp.desc()).first()
    
    @staticmethod
    def get_detection_history(db: Session, camera_id: str, hours: int = 24) -> List[Detection]:
        time_threshold = datetime.utcnow() - timedelta(hours=hours)
        return db.query(Detection).filter(
            Detection.camera_id == camera_id,
            Detection.timestamp >= time_threshold
        ).order_by(Detection.timestamp.desc()).all()
    
    @staticmethod
    def get_detection_stats(db: Session, camera_id: str, hours: int = 24) -> dict:
        time_threshold = datetime.utcnow() - timedelta(hours=hours)
        detections = db.query(Detection).filter(
            Detection.camera_id == camera_id,
            Detection.timestamp >= time_threshold
        ).all()
        
        if not detections:
            return {
                "total_detections": 0,
                "avg_flood_level": 0.0,
                "max_flood_level": 0.0,
                "min_flood_level": 0.0,
                "last_status": "UNKNOWN"
            }
        
        flood_levels = [d.flood_level for d in detections]
        return {
            "total_detections": len(detections),
            "avg_flood_level": sum(flood_levels) / len(flood_levels),
            "max_flood_level": max(flood_levels),
            "min_flood_level": min(flood_levels),
            "last_status": detections[0].status if detections else "UNKNOWN"
        }

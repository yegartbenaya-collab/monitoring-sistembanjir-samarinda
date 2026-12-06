from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from models.schemas import (
    DetectionResponse, DetectionStats, StatusResponse
)
from services.database_service import DatabaseService
from typing import List

router = APIRouter(prefix="/api", tags=["flood-monitoring"])

@router.get("/status", response_model=StatusResponse)
def get_status(db: Session = Depends(get_db)):
    cameras = DatabaseService.get_all_cameras(db)
    active = [c for c in cameras if c.is_active]
    last_detection = None
    for cam in cameras:
        d = DatabaseService.get_latest_detection(db, cam.id)
        if d and (last_detection is None or d.timestamp > last_detection):
            last_detection = d.timestamp
    
    return StatusResponse(
        status="online",
        cameras_count=len(cameras),
        active_cameras=len(active),
        last_detection=last_detection
    )

@router.get("/detections/latest")
def get_latest_detection(camera_id: str, db: Session = Depends(get_db)):
    detection = DatabaseService.get_latest_detection(db, camera_id)
    if not detection:
        raise HTTPException(status_code=404, detail="No detections found")
    return detection

@router.get("/detections/history", response_model=List[DetectionResponse])
def get_detection_history(camera_id: str, hours: int = 24, db: Session = Depends(get_db)):
    return DatabaseService.get_detection_history(db, camera_id, hours)

@router.get("/detections/stats", response_model=DetectionStats)
def get_detection_stats(camera_id: str, hours: int = 24, db: Session = Depends(get_db)):
    stats = DatabaseService.get_detection_stats(db, camera_id, hours)
    return DetectionStats(**stats)

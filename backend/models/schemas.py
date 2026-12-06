from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class CameraBase(BaseModel):
    id: str
    name: str
    stream_url: str
    threshold_warning: float = 30.0
    threshold_danger: float = 60.0

class CameraCreate(CameraBase):
    pass

class CameraResponse(CameraBase):
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class DetectionBase(BaseModel):
    camera_id: str
    flood_level: float
    status: str
    confidence: float
    objects_detected: Optional[str] = None

class DetectionCreate(DetectionBase):
    pass

class DetectionResponse(DetectionBase):
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True

class DetectionStats(BaseModel):
    total_detections: int
    avg_flood_level: float
    max_flood_level: float
    min_flood_level: float
    last_status: str

class StatusResponse(BaseModel):
    status: str
    cameras_count: int
    active_cameras: int
    last_detection: Optional[datetime]

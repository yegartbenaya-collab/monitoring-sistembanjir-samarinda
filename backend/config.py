import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./data/flood_monitoring.db"
    YOLO_MODEL: str = "yolov8n.pt"
    FRAME_INTERVAL: int = 3
    THRESHOLD_WARNING: float = 30.0
    THRESHOLD_DANGER: float = 60.0
    
    DEFAULT_CAMERA_URL: str = "https://cctvsamarinda.iconpln.co.id:3388/xmedia/49Ix0TMwMDAEIV0QQ9fQwMhA18LAwEA32cTc0sDUMNXI1NxALzkx18BASKB5YuvzUH0f8W2tMlv91h71AAA/output.m3u8"
    DEFAULT_CAMERA_NAME: str = "Jembatan Mahakam Samarinda"
    DEFAULT_CAMERA_ID: str = "jembatan-mahakam"

    class Config:
        env_file = ".env"

settings = Settings()

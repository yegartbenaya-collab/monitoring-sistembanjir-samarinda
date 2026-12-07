import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "sqlite:///./data/flood_monitoring.db"

    # Deteksi
    USE_YOLO: bool = True           # deteksi objek (mobil/orang) untuk memisahkan dari air
    YOLO_MODEL: str = "yolov8n.pt"
    OBJECT_CONF: float = 0.30       # ambang confidence objek
    OBJECT_DETECT_INTERVAL: float = 2.0  # detik antar deteksi objek (YOLO)
    DETECT_INTERVAL: float = 0.5    # detik antar deteksi air (OpenCV cepat)
    DB_INTERVAL: float = 5.0        # detik antar simpan ke database

    # Streaming
    STREAM_FPS: int = 15            # fps MJPEG
    STREAM_WIDTH: int = 960
    STREAM_HEIGHT: int = 540
    JPEG_QUALITY: int = 70

    # Ambang status
    THRESHOLD_WARNING: float = 30.0
    THRESHOLD_DANGER: float = 60.0

    # Kamera
    CAMERAS_FILE: str = "data/cameras.json"
    DEFAULT_CAMERA_URL: str = ""
    DEFAULT_CAMERA_NAME: str = "Jembatan Mahakam Samarinda"
    DEFAULT_CAMERA_ID: str = ""


settings = Settings()

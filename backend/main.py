import asyncio
import json
import cv2
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models.database import init_db, SessionLocal
from services.database_service import DatabaseService
from services.detector import FloodDetector
from services.stream import CCTVStreamReader
from routes.api import router as api_router
from routes.websocket import router as ws_router, manager

detector: FloodDetector = None
stream_reader: CCTVStreamReader = None
monitoring_task: asyncio.Task = None
LATEST_PAYLOAD: dict = {}

async def stream_and_detect_loop():
    global detector, stream_reader, LATEST_PAYLOAD
    
    print(f"🌊 Starting flood detection loop for {settings.DEFAULT_CAMERA_NAME}...")
    db = SessionLocal()
    camera = DatabaseService.get_camera(db, settings.DEFAULT_CAMERA_ID)
    if not camera:
        camera = DatabaseService.create_camera(
            db=db,
            camera_id=settings.DEFAULT_CAMERA_ID,
            name=settings.DEFAULT_CAMERA_NAME,
            stream_url=settings.DEFAULT_CAMERA_URL,
            threshold_warning=settings.THRESHOLD_WARNING,
            threshold_danger=settings.THRESHOLD_DANGER
        )
    db.close()

    stream_reader = CCTVStreamReader(
        stream_url=settings.DEFAULT_CAMERA_URL,
        interval=settings.FRAME_INTERVAL
    )
    await stream_reader.connect()

    while True:
        try:
            if not stream_reader.is_connected:
                print("🔄 Reconnecting to stream...")
                await stream_reader.connect()
                await asyncio.sleep(2)
                continue

            frame = await stream_reader.read_frame()
            if frame is None:
                await asyncio.sleep(settings.FRAME_INTERVAL)
                continue

            flood_level, objects, confidence = detector.detect_flood(frame)
            status = detector.get_status(
                flood_level,
                threshold_warning=settings.THRESHOLD_WARNING,
                threshold_danger=settings.THRESHOLD_DANGER
            )

            db = SessionLocal()
            try:
                DatabaseService.create_detection(
                    db=db,
                    camera_id=settings.DEFAULT_CAMERA_ID,
                    flood_level=round(flood_level, 2),
                    status=status,
                    confidence=round(confidence, 3),
                    objects_detected=json.dumps(objects)
                )
            finally:
                db.close()

            small_frame = cv2.resize(frame, (640, 360))
            for obj in objects:
                bbox = obj.get("bbox", [])
                if len(bbox) == 4:
                    scale_x = 640 / frame.shape[1]
                    scale_y = 360 / frame.shape[0]
                    x1 = int(bbox[0] * scale_x)
                    y1 = int(bbox[1] * scale_y)
                    x2 = int(bbox[2] * scale_x)
                    y2 = int(bbox[3] * scale_y)
                    
                    color = (255, 0, 0) if obj["label"] == "water" else (0, 165, 255)
                    cv2.rectangle(small_frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(
                        small_frame,
                        f"{obj['label']} {obj.get('confidence', 0):.2f}",
                        (x1, max(15, y1 - 5)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.4,
                        color,
                        1
                    )

            frame_b64 = stream_reader.frame_to_base64(small_frame)

            ws_payload = {
                "timestamp": datetime.utcnow().isoformat(),
                "camera_id": settings.DEFAULT_CAMERA_ID,
                "camera_name": settings.DEFAULT_CAMERA_NAME,
                "flood_level": round(flood_level, 2),
                "status": status,
                "confidence": round(confidence, 3),
                "objects": objects,
                "frame": frame_b64
            }

            await manager.broadcast(settings.DEFAULT_CAMERA_ID, ws_payload)
            LATEST_PAYLOAD = ws_payload

        except Exception as e:
            print(f"⚠️ Error in detection loop: {e}")

        await asyncio.sleep(settings.FRAME_INTERVAL)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global detector, monitoring_task
    print("🚀 Initializing Flood Monitoring System...")
    init_db()
    detector = FloodDetector(model_name=settings.YOLO_MODEL)
    monitoring_task = asyncio.create_task(stream_and_detect_loop())
    yield
    print("🛑 Shutting down Flood Monitoring System...")
    if monitoring_task:
        monitoring_task.cancel()
    if stream_reader:
        stream_reader.disconnect()

app = FastAPI(
    title="Flood Monitoring API - Samarinda",
    description="Real-time CCTV Flood Monitoring System with YOLOv8",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(ws_router)

@app.get("/")
def root():
    return {
        "app": "Flood Monitoring System - Samarinda",
        "status": "online",
        "docs": "/docs",
        "camera": settings.DEFAULT_CAMERA_NAME
    }

@app.get("/api/live")
def live_payload():
    if not LATEST_PAYLOAD:
        raise HTTPException(status_code=404, detail="Belum ada frame terdeteksi")
    return LATEST_PAYLOAD

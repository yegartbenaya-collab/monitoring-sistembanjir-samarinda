from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models.database import init_db
from services.camera_manager import manager
from routes.api import router as api_router
from routes.websocket import router as ws_router
from routes.camera import router as camera_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Initializing Flood Monitoring System (multi-camera)...")
    init_db()
    manager.start_default()
    yield
    print("🛑 Shutting down...")
    manager._stop_active()


app = FastAPI(
    title="Flood Monitoring API - Samarinda",
    description="Real-time multi-camera CCTV flood monitoring (Samarinda)",
    version="2.0.0",
    lifespan=lifespan,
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
app.include_router(camera_router)


@app.get("/")
def root():
    active = manager.get_active()
    return {
        "app": "Flood Monitoring System - Samarinda",
        "status": "online",
        "docs": "/docs",
        "cameras": len(manager.cameras),
        "active": active["name"] if active else None,
        "video": "/api/video",
    }

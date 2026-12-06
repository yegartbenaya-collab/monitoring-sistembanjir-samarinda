import asyncio
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from services.camera_manager import manager
from config import settings

router = APIRouter(prefix="/api", tags=["camera"])


@router.get("/cameras")
def list_cameras():
    return manager.list_cameras()


@router.get("/cameras/active")
def active_camera():
    return manager.get_active() or {}


@router.post("/reload")
def reload_cameras():
    return {"ok": True, "count": manager.reload()}


@router.post("/select")
def select_camera(camera_id: str = Query(...)):
    ok = manager.select(camera_id)
    if not ok:
        return {"ok": False, "detail": "camera tidak ditemukan"}
    return {"ok": True, "active": manager.get_active()}


@router.get("/live")
def live_status():
    return manager.get_status() or {"status": "connecting"}


async def _mjpeg_generator():
    boundary = b"--frame\r\n"
    while True:
        jpeg = manager.get_jpeg()
        if jpeg:
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n"
                   b"Content-Length: " + str(len(jpeg)).encode() + b"\r\n\r\n"
                   + jpeg + b"\r\n")
        await asyncio.sleep(1.0 / max(1, settings.STREAM_FPS))


@router.get("/video")
def video_stream():
    return StreamingResponse(
        _mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )

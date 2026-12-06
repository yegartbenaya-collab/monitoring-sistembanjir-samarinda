import cv2
import asyncio
from typing import Optional, Callable
import base64
import numpy as np

class CCTVStreamReader:
    def __init__(self, stream_url: str, interval: int = 3):
        self.stream_url = stream_url
        self.interval = interval
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_connected = False
        
    def _connect_sync(self):
        if self.cap:
            self.cap.release()
        self.cap = cv2.VideoCapture(self.stream_url)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if self.cap.isOpened():
            self.is_connected = True
            print(f"✅ Connected to stream: {self.stream_url}")
        else:
            self.is_connected = False
            print(f"❌ Failed to open stream: {self.stream_url}")

    async def connect(self):
        """Connect to CCTV stream without blocking event loop"""
        try:
            await asyncio.to_thread(self._connect_sync)
        except Exception as e:
            print(f"❌ Error connecting to stream: {e}")
            self.is_connected = False

    def _read_frame_sync(self) -> Optional[np.ndarray]:
        if not self.cap or not self.is_connected:
            return None
        # Flush buffered frames so HLS stays near real-time
        for _ in range(3):
            self.cap.grab()
        ret, frame = self.cap.read()
        if ret:
            return frame
        self.is_connected = False
        return None
    
    async def read_frame(self) -> Optional[np.ndarray]:
        """Read single frame from stream"""
        try:
            return await asyncio.to_thread(self._read_frame_sync)
        except Exception as e:
            print(f"Error reading frame: {e}")
            self.is_connected = False
            return None
    
    def frame_to_base64(self, frame: np.ndarray) -> str:
        """Convert frame to base64 string"""
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        return base64.b64encode(buffer).decode('utf-8')
    
    async def continuous_capture(self, callback: Callable):
        """Continuously capture frames and call callback"""
        while True:
            frame = await self.read_frame()
            if frame is not None:
                await callback(frame)
            await asyncio.sleep(self.interval)
    
    def disconnect(self):
        """Disconnect from stream"""
        if self.cap:
            self.cap.release()
            self.is_connected = False
            print("🔌 Disconnected from stream")

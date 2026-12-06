# Flood Monitoring System - Samarinda

Real-time CCTV flood monitoring system with AI (YOLOv8) detection, using live public CCTV feeds from Samarinda.

## Fitur

- 🔴 Live CCTV streaming dari Samarinda (ATCS)
- 🤖 Deteksi banjir AI (YOLOv8)
- 📊 Dashboard real-time via WebSocket
- 📈 Grafik ketinggian air 24 jam
- 📋 Riwayat deteksi
- 🚦 Status otomatis: AMAN / SIAGA / BANJIR

## Arsitektur

```
CCTV Samarinda (HLS/m3u8) → Backend FastAPI (OpenCV + YOLOv8) → WebSocket → Frontend Next.js
                                    ↓
                              SQLite Database
```

## Tech Stack

| Layer | Teknologi |
|-------|-----------|
| Backend | FastAPI, Uvicorn |
| AI/CV | YOLOv8 (ultralytics), OpenCV |
| Database | SQLite + SQLAlchemy |
| Frontend | Next.js 14, React, TypeScript |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Real-time | WebSocket |

## Struktur Folder

```
flood-monitoring-sistem/
├── backend/
│   ├── main.py              # Entry point FastAPI
│   ├── config.py            # Settings
│   ├── requirements.txt
│   ├── .env
│   ├── models/              # Database & schemas
│   ├── services/            # Detector, stream, DB service
│   ├── routes/              # API & WebSocket routes
│   └── data/                # SQLite DB
├── frontend/
│   ├── app/                 # Next.js app router
│   ├── components/          # UI components
│   ├── lib/                 # API client
│   └── .env.local
└── README.md
```

## Setup Backend

```powershell
# Buat conda env (Python 3.11)
conda create -p D:\conda_envs\flood python=3.11 -y

# Install dependencies
D:\conda_envs\flood\python.exe -m pip install -r backend\requirements.txt

# Jalankan backend
cd backend
D:\conda_envs\flood\python.exe -m uvicorn main:app --reload --port 8000
```

Backend akan:
1. Connect ke CCTV Samarinda (Jembatan Mahakam)
2. Deteksi banjir tiap 3 detik dengan YOLOv8
3. Simpan hasil ke SQLite
4. Broadcast ke WebSocket

Akses API docs: http://localhost:8000/docs

## Setup Frontend

```powershell
cd frontend
npm install
npm run dev
```

Akses dashboard: http://localhost:3000

## Konfigurasi

### Backend (.env)

```
DATABASE_URL=sqlite:///./data/flood_monitoring.db
YOLO_MODEL=yolov8n.pt
FRAME_INTERVAL=3
THRESHOLD_WARNING=30.0
THRESHOLD_DANGER=60.0
DEFAULT_CAMERA_URL=<url_stream_m3u8>
DEFAULT_CAMERA_NAME=Jembatan Mahakam Samarinda
DEFAULT_CAMERA_ID=jembatan-mahakam
```

### Frontend (.env.local)

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=localhost:8000
```

## API Endpoints

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/status` | Status sistem |
| GET | `/api/cameras` | List kamera |
| POST | `/api/cameras` | Tambah kamera |
| GET | `/api/detections/latest?camera_id=X` | Deteksi terbaru |
| GET | `/api/detections/history?camera_id=X&hours=24` | Riwayat |
| GET | `/api/detections/stats?camera_id=X` | Statistik |
| WS | `/ws/stream/{camera_id}` | Real-time stream |

## Status Banjir

| Level | Status | Warna |
|-------|--------|-------|
| 0-30% | AMAN | 🟢 Hijau |
| 30-60% | SIAGA | 🟡 Kuning |
| 60-100% | BANJIR | 🔴 Merah |

## Sumber CCTV

CCTV publik Samarinda dari [ATCS Indonesia](https://atcsindonesia.com/cctv/samarinda) (202 kamera).

## Catatan

- Model YOLOv8n dioptimalkan untuk CPU (ringan)
- Stream interval default 3 detik (bisa diubah di `.env`)
- Untuk akurasi lebih tinggi bisa ganti ke `yolov8s.pt` (butuh GPU lebih kuat)

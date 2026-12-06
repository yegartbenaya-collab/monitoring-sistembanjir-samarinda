# QUICK START - Flood Monitoring System Samarinda

## 🚀 Jalankan dalam 3 langkah (2 terminal)

### Terminal 1: Backend (FastAPI)

```powershell
cd D:\flood-monitoring-sistem\backend

# Jalankan backend
D:\conda_envs\flood\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Output yang diharapkan:**
```
🚀 Initializing Flood Monitoring System...
✅ Connected to stream: https://cctvsamarinda.iconpln.co.id:3388/xmedia/...
🌊 Starting flood detection loop for Jembatan Mahakam Samarinda...
Uvicorn running on http://0.0.0.0:8000
```

Akses:
- API Docs: http://localhost:8000/docs
- Root: http://localhost:8000

---

### Terminal 2: Frontend (Next.js)

```powershell
cd D:\flood-monitoring-sistem\frontend

# Development mode
npm run dev
```

**Output yang diharapkan:**
```
  ▲ Next.js 14.1.0
  - Local:        http://localhost:3000
  - Environments: .env.local
```

Akses dashboard: **http://localhost:3000**

---

## 📊 Dashboard Features

| Komponen | Fungsi |
|----------|--------|
| **Video Stream** | Live CCTV Jembatan Mahakam + AI overlay |
| **Status Card** | Real-time status (AMAN/SIAGA/BANJIR) |
| **Flood Chart** | Grafik ketinggian air 24 jam |
| **History Table** | Riwayat deteksi dengan timestamp |

---

## 🔧 Troubleshooting

### Backend gabungan stream error?
```
Error: Failed to open stream
```
**Solusi:** Stream ATCS kadang offline. Cek di https://atcsindonesia.com/cctv/samarinda

### WebSocket connection error?
```
Error: Failed to connect WebSocket
```
**Solusi:** Pastikan backend jalan di `localhost:8000` & frontend di `localhost:3000`

### Database error?
```
No space left on device
```
**Solusi:** Sudah fixed, semua data di `D:\`

---

## 📁 File Struktur

```
D:\flood-monitoring-sistem\
├── backend/
│   ├── main.py                    # Entry point
│   ├── config.py                  # Settings
│   ├── models/database.py         # SQLite + schemas
│   ├── services/
│   │   ├── detector.py           # YOLOv8 flood AI
│   │   ├── stream.py             # CCTV reader
│   │   └── database_service.py   # DB CRUD
│   ├── routes/
│   │   ├── api.py                # REST endpoints
│   │   └── websocket.py          # WebSocket stream
│   └── data/flood_monitoring.db  # SQLite database
│
├── frontend/
│   ├── app/page.tsx              # Main dashboard
│   ├── components/
│   │   ├── VideoStream.tsx       # Live video canvas
│   │   ├── StatusCard.tsx        # Status badge
│   │   ├── FloodChart.tsx        # Recharts graph
│   │   └── HistoryTable.tsx      # Detection history
│   └── lib/api.ts                # API client
│
└── README.md                      # Full documentation
```

---

## 🌊 AI Detection Algorithm

```
Frame dari CCTV (1920x1080)
        ↓
Resize ke 640x640 (YOLOv8 optimal)
        ↓
YOLOv8 Nano Inference
        ↓
Deteksi "water" / genangan
        ↓
Hitung % area air ÷ total pixel
        ↓
Determine Status (AMAN/SIAGA/BANJIR)
        ↓
Simpan ke SQLite + Broadcast WebSocket
        ↓
Dashboard update real-time
```

---

## 📡 API Endpoints

Docs lengkap di: http://localhost:8000/docs

```
GET  /api/status                           → System health
GET  /api/cameras                          → List kamera
POST /api/cameras                          → Tambah kamera
GET  /api/detections/latest?camera_id=X   → Deteksi terbaru
GET  /api/detections/history?camera_id=X  → Riwayat 24 jam
GET  /api/detections/stats?camera_id=X    → Min/max/avg
WS   /ws/stream/{camera_id}                → Real-time WebSocket
```

---

## 🎯 Next Steps

1. **Verifikasi stream jalan:** Check backend logs
2. **Lihat deteksi live:** Buka http://localhost:3000
3. **Monitor API:** http://localhost:8000/docs
4. **Customize threshold:** Edit `.env` backend

---

## 📝 Catatan

- **Model:** YOLOv8 Nano (cepat, cocok CPU)
- **Interval:** 3 detik per frame (bisa diubah)
- **Database:** SQLite, auto-backup di `data/`
- **Stream:** ATCS Indonesia Samarinda (202 kamera publik)

---

## 🛑 Stop

```powershell
# Backend: Ctrl + C
# Frontend: Ctrl + C
```

---

**Status:** ✅ Production Ready  
**Version:** 1.0.0  
**Last Updated:** 2026-12-06

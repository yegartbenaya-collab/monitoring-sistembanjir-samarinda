# Flood Monitoring System — Samarinda

Sistem pemantauan banjir **real-time multi-kamera** untuk Samarinda, memakai feed CCTV publik ATCS Samarinda. Deteksi genangan air berbasis OpenCV (cepat), video streaming halus (MJPEG ~15fps), dan dashboard web bisa pilih lokasi jalan mana yang mau dipantau.

## Fitur

- 📍 **Multi-kamera**: pilih dari ~79 titik jalan Samarinda (termasuk grup **Area UNMUL**)
- 🎥 **Video halus** — HLS langsung di browser (hls.js), rendah latensi
- 🤖 **Deteksi cepat** OpenCV → **mask air semi-transparan** + status AMAN / SIAGA / BANJIR
- 📊 Dashboard: status, grafik ketinggian air 24 jam, riwayat per kamera
- 🔁 Auto-ganti kamera tanpa restart
- ⚙️ YOLO opsional untuk label objek (default OFF)

## Arsitektur

```
CCTV Samarinda (HLS/m3u8) → Backend FastAPI (capture thread + OpenCV) → /api/video (MJPEG)
                                                            ↓
                                                     SQLite (riwayat)
                                                            ↓
                                          Frontend Next.js (dashboard + pilih kamera)
```

- **Hanya 1 kamera aktif** diproses pada satu waktu (hemat CPU). Ganti kamera → reconnect ~1-2 dtk.
- Capture thread membaca stream (~15-20fps), deteksi tiap ~0.5 dtk (OpenCV ~20ms), simpan DB tiap ~5 dtk.

## Tech Stack

| Layer | Teknologi |
|-------|-----------|
| Backend | FastAPI, Uvicorn |
| Deteksi | OpenCV (YOLOv8 opsional) |
| DB | SQLite + SQLAlchemy |
| Frontend | Next.js + React + TypeScript |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Streaming | MJPEG (multipart) |

## Struktur

```
backend/
  main.py                 # app + lifespan (start kamera default)
  config.py               # settings
  services/camera_manager.py  # capture thread, ganti kamera, MJPEG frame
  services/detector.py    # deteksi OpenCV cepat (+YOLO opsional)
  routes/camera.py        # /api/cameras, /api/select, /api/video, /api/live
  routes/api.py           # /api/status, /api/detections/*
  scripts/build_cameras.py# scrape daftar kamera -> data/cameras.json
  data/cameras.json       # registry kamera (nama + m3u8)
frontend/
  app/page.tsx            # dashboard
  app/api/config/route.ts # kirim backend_url ke browser
  components/CameraSelector.tsx, VideoStream.tsx, ...
  lib/api.ts
```

## Menjalankan (lokal)

```powershell
# Backend
cd backend
D:\conda_envs\flood\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000

# Frontend
cd frontend
$env:BACKEND_URL="http://localhost:8000"
npm run dev
```

Buka http://localhost:3000 — pilih kamera di dropdown.

Atau pakai **`START.bat`** (auto: backend + frontend + 2 Cloudflare tunnel + watchdog + auto-start login). URL publik tersimpan di `URLS.txt`. `STOP.bat` untuk mematikan.

## API

| Method | Endpoint | Fungsi |
|--------|----------|--------|
| GET | `/api/cameras` | Daftar kamera Samarinda |
| GET | `/api/cameras/active` | Kamera aktif |
| POST | `/api/select?camera_id=X` | Ganti kamera aktif |
| GET | `/api/video` | Stream MJPEG kamera aktif |
| GET | `/api/live` | Status deteksi terbaru |
| GET | `/api/detections/history?camera_id=X&hours=24` | Riwayat |
| GET | `/api/detections/stats?camera_id=X` | Statistik |

Docs interaktif: `/docs`.

## Kamera

Daftar dibuat oleh `scripts/build_cameras.py` (scrape ATCS Samarinda, filter jalan utama → `data/cameras.json`). Jika ada stream kedaluwarsa/tak jalan, jalankan ulang:

```powershell
cd backend
D:\conda_envs\flood\python.exe scripts\build_cameras.py
```

**Area UNMUL**: grup khusus berisi kamera di sekitar Gunung Kelua / jalur menuju UNMUL
(M. Yamin, Mugirejo, Pramuka, Sempaja, Bung Tomo, Lembuswana, dll). Tambah/perbarui:

```powershell
D:\conda_envs\flood\python.exe scripts\add_unmul.py
# lalu muat ulang tanpa restart:
curl -X POST http://localhost:8000/api/reload
```

## Status

| Level | Status |
|-------|--------|
| 0–30% | AMAN 🟢 |
| 30–60% | SIAGA 🟡 |
| 60–100% | BANJIR 🔴 |

## Catatan

- Deteksi default pakai OpenCV (cepat). Nyalakan YOLO dengan `USE_YOLO=true` di `.env` (butuh `pip install ultralytics`, lambat di CPU).
- Stream berasal dari kanal publik ATCS; ketersediaan mengikuti pengelola.
- Untuk hosting permanen: frontend bisa ke Vercel (set env `BACKEND_URL` ke URL backend), backend butuh host yang menjalankan proses terus-menerus.

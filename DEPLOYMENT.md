# Deployment Guide - Vercel + Render

## 🌍 Deploy ke Production

Sistem ini akan jalan di:
- **Frontend:** https://xxx.vercel.app (Vercel)
- **Backend:** https://xxx.onrender.com (Render)

---

## 📋 Prerequisites

- GitHub account
- Vercel account (free)
- Render account (free)

---

## Step 1: Push ke GitHub

```powershell
cd D:\flood-monitoring-sistem

# Initialize git
git init
git add .
git commit -m "Initial commit: Flood Monitoring System"

# Add remote (ganti USERNAME dengan username GitHub kamu)
git remote add origin https://github.com/yegartbenaya/flood-monitoring-sistem.git
git branch -M main
git push -u origin main
```

**Atau buka GitHub Desktop & push manual.**

---

## Step 2: Deploy Backend ke Render

1. **Buka** https://render.com
2. **Login** dengan GitHub account
3. **Klik** "New +" → "Web Service"
4. **Connect repository** → pilih `flood-monitoring-sistem`
5. **Isi form:**
   - Name: `flood-backend`
   - Environment: `Docker`
   - Build Command: (kosongkan)
   - Start Command: (kosongkan)
   - Plan: **Free**
6. **Deploy!**

**Output:** Dapat URL seperti `https://flood-backend-xxx.onrender.com`

---

## Step 3: Deploy Frontend ke Vercel

1. **Buka** https://vercel.com
2. **Login** dengan GitHub
3. **Klik** "Add New" → "Project"
4. **Import repository** → `flood-monitoring-sistem`
5. **Framework preset:** Next.js (auto-detect)
6. **Root directory:** `frontend`
7. **Environment variables:**
   ```
   NEXT_PUBLIC_API_URL = https://flood-backend-xxx.onrender.com
   NEXT_PUBLIC_WS_URL = flood-backend-xxx.onrender.com
   ```
8. **Deploy!**

**Output:** Dapat URL seperti `https://flood-monitoring-xxx.vercel.app`

---

## ✅ Verifikasi

Setelah deploy selesai:

1. **Buka dashboard:** https://flood-monitoring-xxx.vercel.app
2. **Lihat console browser** (F12) untuk WebSocket connection
3. **Cek backend** https://flood-backend-xxx.onrender.com/docs

---

## ⚠️ Catatan Penting

### Render Free Tier
- Backend akan **tidur** setelah 15 menit idle
- Saat pertama kali dipanggil, perlu **~30 detik** untuk bangun (cold start)
- Cocok untuk demo, kurang ideal untuk monitoring 24/7

### Upgrade (Opsional)
Kalau mau AI jalan terus-menerus, upgrade Render ke paid plan (~$7/bulan).

---

## 🔄 Deployment Workflow

```
1. Edit kode lokal
   ↓
2. git add . && git commit -m "..."
   ↓
3. git push origin main
   ↓
4. Render & Vercel auto-detect perubahan
   ↓
5. Auto build & deploy
   ↓
6. Website update otomatis! ✨
```

---

## 🆘 Troubleshooting

**WebSocket connection failed?**
- Tunggu 30 detik (backend Render lagi bangun)
- Cek di browser console: F12 → Console

**API 502 Bad Gateway?**
- Backend Render masih start-up, tunggu lagi

**Video tidak muncul?**
- Cek CCTV stream masih online di https://atcsindonesia.com/cctv/samarinda

---

## 📊 URL Akhir

Setelah selesai:

```
Dashboard: https://flood-monitoring-xxx.vercel.app
API Docs:  https://flood-backend-xxx.onrender.com/docs
API Root:  https://flood-backend-xxx.onrender.com
```

**Share URL dashboard ke teman/keluarga biar bisa monitor banjir Samarinda real-time!** 🌊

---

## 🎯 Done!

Sistem monitoring banjir Samarinda sekarang **LIVE di internet!** 🚀

# 🚀 DEPLOY DENGAN GITHUB DESKTOP (Mudah!)

## Step 1: Download & Install GitHub Desktop

1. Buka: https://desktop.github.com
2. Download file `.exe`
3. Install (next-next-finish)
4. Buka GitHub Desktop

---

## Step 2: Login GitHub

1. Di GitHub Desktop, klik **"File"** → **"Options"**
2. Tab **"Accounts"**
3. Klik **"Sign in"** → login dengan GitHub account kamu
   - Username: `yegartbenaya`
   - Password: (password GitHub kamu)
4. **Continue**

---

## Step 3: Publish Repository

1. Klik **"File"** → **"Clone Repository"**
   - **ATAU** langsung klik **"Create a New Repository on Your Hard Drive"**

2. Kalau buat baru, isi:
   - **Name:** `flood-monitoring-sistem`
   - **Local Path:** `D:\flood-monitoring-sistem`
   - Klik **"Create Repository"**

3. **ATAU** kalau sudah ada folder, buka folder itu:
   - **File** → **"Open in Terminal"** (buka cmd di folder)
   - Ketik: `dir` (cek ada `README.md`)
   - Buka GitHub Desktop lagi
   - **File** → **"Add Local Repository"**
   - Pilih `D:\flood-monitoring-sistem`

---

## Step 4: Stage & Commit Semua File

1. Di panel kiri, klik tab **"Changes"**
2. Kamu akan lihat SEMUA file (berwarna merah = baru/berubah)
3. Klik checkbox **"Select All"** (atas kiri)
4. Di bawah, ada field:
   - **Summary:** ketik `Initial commit: Flood Monitoring System v1.0`
   - **Description:** (opsional)
5. Klik **"Commit to main"**

---

## Step 5: Publish ke GitHub

1. Setelah commit, klik tombol besar **"Publish repository"** (atas kanan)
2. Muncul dialog:
   - **Name:** `flood-monitoring-sistem` (default)
   - **Description:** `Real-time CCTV flood monitoring with AI (YOLOv8)`
   - **Keep this code private:** (uncheck ✗ biar public)
3. Klik **"Publish Repository"**

**TUNGGU...** (biasanya 1-2 menit)

**Done!** Repository sekarang online di: https://github.com/yegartbenaya/flood-monitoring-sistem

---

## Step 6: Deploy Backend ke Render

1. Buka: https://render.com
2. **Sign up / Login** dengan GitHub account
3. Klik **"New +"** → **"Web Service"**
4. Di "Connect a repository", pilih `flood-monitoring-sistem`
5. Isi form:
   ```
   Name:              flood-backend
   Environment:       Docker
   Build Command:     (kosongkan)
   Start Command:     (kosongkan)
   Plan:              Free
   ```
6. Scroll ke bawah, klik **"Advanced"**
7. Di **"Environment Variables"**, tambah:
   ```
   NEXT_PUBLIC_API_URL = https://flood-backend-xxx.onrender.com
   ```
   (ganti `xxx` dengan nama yang diberikan Render)

8. Klik **"Create Web Service"**

**TUNGGU ~5-10 MENIT** (Render sedang build Docker)

**Selesai!** Backend dapat URL seperti: `https://flood-backend-xxx.onrender.com`

---

## Step 7: Deploy Frontend ke Vercel

1. Buka: https://vercel.com
2. **Sign up / Login** dengan GitHub
3. Klik **"Add New"** → **"Project"**
4. Di daftar repository, cari `flood-monitoring-sistem`
5. Klik **"Import"**
6. Configure project:
   ```
   Framework Preset:    Next.js (auto-detect)
   Root Directory:      ./frontend
   ```
7. Scroll ke **"Environment Variables"**, tambah:
   ```
   NEXT_PUBLIC_API_URL  =  https://flood-backend-xxx.onrender.com
   NEXT_PUBLIC_WS_URL   =  flood-backend-xxx.onrender.com
   ```
8. Klik **"Deploy"**

**TUNGGU ~2-3 MENIT** (Vercel sedang build)

**Selesai!** Frontend dapat URL seperti: `https://flood-monitoring-xxx.vercel.app`

---

## ✅ Verification

Setelah semua selesai, buka:

```
Dashboard:  https://flood-monitoring-xxx.vercel.app
API Docs:   https://flood-backend-xxx.onrender.com/docs
```

**Cek:**
1. Dashboard muncul? ✅
2. Video live mulai jalan? (tunggu ~30 detik, Render lagi bangun)
3. Status badge update?
4. Buka F12 → Console, ada error?

---

## 📝 Edit & Auto-Deploy

Setelah deploy, setiap kali kamu edit kode:

1. Di GitHub Desktop, ubah file (di VS Code / text editor)
2. GitHub Desktop auto-detect perubahan
3. Klik tab **"Changes"**
4. Ketik pesan di **"Summary"** (contoh: "Fix API endpoint")
5. Klik **"Commit to main"**
6. Klik **"Push origin"** (atas)

**OTOMATIS:** Render & Vercel akan:
- Pull perubahan terbaru
- Rebuild & redeploy
- Website update dalam 2-5 menit ✨

---

## 🎯 Done!

Sistem monitoring banjir Samarinda sekarang **LIVE & AUTO-UPDATE!** 🌊🚀

**Share URL:** https://flood-monitoring-xxx.vercel.app ke teman & keluarga!

---

## 🆘 Troubleshooting

**"Render deployment failed"?**
- Cek Logs di Render dashboard
- Biasanya: memory habis (upgrade ke paid) atau dependency error

**"WebSocket connection failed"?**
- Tunggu 30 detik (backend Render lagi cold start)
- Refresh halaman

**"Cannot find module"?**
- Pastikan tidak ada typo di `requirements.txt`
- Cek `frontend/package.json` sudah update

**Mau banding dengan localhost?**
- Localhost: `npm run dev` (terminal 1) + `uvicorn main:app --reload` (terminal 2)
- Production: GitHub Desktop push → auto-deploy ✨


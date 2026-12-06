# ⚙️ GitHub Actions Auto-Deploy Setup

Sistem akan **auto-deploy ke Render + Vercel** setiap kali kamu push ke GitHub!

---

## 📋 Setup (5 Menit)

### **Step 1: Siapkan Deploy Hooks**

#### **A. Render Deploy Hook**

1. Buka https://dashboard.render.com
2. Pilih service `flood-backend`
3. Klik **"Settings"** (tab di atas)
4. Scroll ke **"Deploy Hook"**
5. Copy URL (format: `https://api.render.com/deploy/srv-...`)

#### **B. Vercel Deploy Hook**

1. Buka https://vercel.com/dashboard
2. Pilih project `flood-monitoring-xxx`
3. Klik **"Settings"** → **"Git"**
4. Scroll ke **"Deploy Hooks"**
5. Klik **"Create Hook"** → ganti nama jadi `main`
6. Copy URL (format: `https://api.vercel.com/v1/integrations/deploy/...`)

---

### **Step 2: Setup GitHub Secrets**

1. Buka repository: https://github.com/yegartbenaya-collab/monitoring-sistembanjir-samarinda
2. Klik **"Settings"** (tab atas)
3. Di sidebar, klik **"Secrets and variables"** → **"Actions"**
4. Klik **"New repository secret"**

**Tambah Secret 1:**
```
Name:  RENDER_DEPLOY_HOOK_URL
Value: (paste URL dari Render di atas)
```
Klik **"Add secret"**

**Tambah Secret 2:**
```
Name:  VERCEL_DEPLOY_HOOK_URL
Value: (paste URL dari Vercel di atas)
```
Klik **"Add secret"**

---

### **Step 3: Test Auto-Deploy**

Edit file apapun (contoh: ubah README.md):

```powershell
cd D:\flood-monitoring-sistem

# Edit file
# (edit README.md di text editor)

# Commit & push
git add .
git commit -m "Test auto-deploy"
git push origin main
```

**Monitor:**
1. Buka https://github.com/yegartbenaya-collab/monitoring-sistembanjir-samarinda
2. Klik **"Actions"** (tab atas)
3. Lihat workflow `Deploy Flood Monitoring System` jalan?
4. Tunggu 10 menit, cek Render + Vercel deploy...

---

## ✅ Verifikasi Deploy Berhasil

Setelah workflow selesai:

1. **Render:** https://dashboard.render.com → pilih `flood-backend` → cek log
2. **Vercel:** https://vercel.com → pilih project → cek "Deployments"
3. **Dashboard:** Buka https://flood-monitoring-xxx.vercel.app → test live

---

## 🔄 Workflow Setelah Setup

Setiap kali kamu:

```powershell
# 1. Edit kode lokal
# (edit file di VS Code)

# 2. Push ke GitHub
git add .
git commit -m "Fix: improve flood detection accuracy"
git push origin main

# 3. GitHub Actions OTOMATIS:
# ✅ Run workflow
# ✅ Trigger Render deploy (backend)
# ✅ Trigger Vercel deploy (frontend)

# 4. Tunggu 10 menit...
# ✅ Website update otomatis! 🎉
```

---

## 📝 Edit & Deploy Cheat Sheet

**Edit Backend:**
```powershell
# Edit file di: D:\flood-monitoring-sistem\backend\services\detector.py
# Lalu:
git add backend/
git commit -m "Improve YOLO detection logic"
git push origin main
# ✅ Auto-deploy ke Render
```

**Edit Frontend:**
```powershell
# Edit file di: D:\flood-monitoring-sistem\frontend\components\StatusCard.tsx
# Lalu:
git add frontend/
git commit -m "Update status card styling"
git push origin main
# ✅ Auto-deploy ke Vercel
```

**Edit Dokumentasi:**
```powershell
# Edit file: README.md
# Lalu:
git add README.md
git commit -m "Update documentation"
git push origin main
# ✅ GitHub auto-update
```

---

## 🆘 Troubleshooting

**"Actions tidak jalan"?**
- Pastikan Secrets sudah di-setup (Step 2)
- Cek di **Settings** → **Secrets and variables** → **Actions**

**"Deploy Hook URL kosong/salah"?**
- Re-generate deploy hook di Render/Vercel
- Update secret di GitHub

**"Backend masih error"?**
- Cek Render logs: https://dashboard.render.com → pilih service → "Logs"
- Mungkin dependency error atau memory habis

**"Frontend tidak update"?**
- Vercel biasanya auto-detect push (Git integration)
- Kalau tidak, trigger manual hook atau re-connect GitHub

---

## 🎯 Done!

Sistem monitoring banjir Samarinda sekarang **fully automated!** 🌊

Setiap push → auto build & deploy → website update ✨

---

**Next:** Customize sistem sesuai kebutuhan:
- Tambah kamera baru
- Adjust threshold banjir
- Custom alert notifikasi (Telegram/WhatsApp)
- Multi-location monitoring

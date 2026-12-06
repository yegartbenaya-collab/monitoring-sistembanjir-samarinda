# ============================================================
#  Flood Monitoring - AUTO RUNNER (1 klik)
#  - Start backend (uvicorn) jika belum jalan
#  - Start backend tunnel (cloudflared) -> ambil URL publik
#  - Start frontend (next) dengan env otomatis ke URL backend
#  - Start frontend tunnel (cloudflared) -> ambil URL publik
#  - Watchdog: restart otomatis jika ada yang mati
#  - Simpan URL ke URLS.txt & buka browser
# ============================================================

$ErrorActionPreference = "SilentlyContinue"
$root   = "D:\flood-monitoring-sistem"
$python = "D:\conda_envs\flood\python.exe"
$cf     = Join-Path $root "cloudflared.exe"
$urlsFile = Join-Path $root "URLS.txt"

function Test-Port($port) {
    try { return (Test-NetConnection -ComputerName 127.0.0.1 -Port $port -WarningAction SilentlyContinue).TcpTestSucceeded }
    catch { return $false }
}

function Get-TunnelUrl($logPath) {
    if (-not (Test-Path $logPath)) { return $null }
    $m = Select-String -Path $logPath -Pattern "https://[a-z0-9-]+\.trycloudflare\.com" -ErrorAction SilentlyContinue |
         Select-Object -First 1
    if ($m) { return ($m.Matches[0].Value) }
    return $null
}

function Start-Tunnel($port, $logPath) {
    Remove-Item $logPath -Force -ErrorAction SilentlyContinue
    $proc = Start-Process -FilePath $cf `
        -ArgumentList @("tunnel", "--url", "http://localhost:$port", "--logfile", $logPath) `
        -WindowStyle Hidden -PassThru
    $url = $null
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        $url = Get-TunnelUrl $logPath
        if ($url) { break }
    }
    return [pscustomobject]@{ Proc = $proc; Url = $url; Port = $port; Log = $logPath }
}

function Ensure-Backend {
    if (-not (Test-Port 8000)) {
        Write-Host "[*] Menjalankan backend (uvicorn :8000)..." -ForegroundColor Cyan
        Start-Process -FilePath $python `
            -ArgumentList @("-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000") `
            -WorkingDirectory (Join-Path $root "backend") -WindowStyle Minimized
        for ($i = 0; $i -lt 20; $i++) { Start-Sleep 1; if (Test-Port 8000) { break } }
    } else {
        Write-Host "[=] Backend sudah jalan di :8000" -ForegroundColor DarkGray
    }
}

function Ensure-Frontend($backendUrl) {
    $env:NEXT_PUBLIC_API_URL = $backendUrl
    $env:NEXT_PUBLIC_WS_URL  = ($backendUrl -replace '^https?://', '')
    # Selalu (re)start frontend agar env menunjuk ke URL backend terbaru
    Get-CimInstance Win32_Process -Filter "Name='node.exe'" |
        Where-Object { $_.CommandLine -like "*next*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep 1
    Write-Host "[*] Menjalankan frontend (next :3000)..." -ForegroundColor Cyan
    Start-Process -FilePath "cmd.exe" -ArgumentList @("/c", "npm run dev") `
        -WorkingDirectory (Join-Path $root "frontend") -WindowStyle Minimized
    for ($i = 0; $i -lt 40; $i++) { Start-Sleep 1; if (Test-Port 3000) { break } }
}

function Save-And-Open($backendUrl, $frontendUrl) {
    $content = @"
=== FLOOD MONITORING - URL PUBLIK ===
Waktu       : $(Get-Date)
Dashboard   : $frontendUrl
API Docs    : $backendUrl/docs
API Base    : $backendUrl

CATATAN: URL ini berubah tiap restart. Biarkan jendela ini tetap terbuka.
"@
    Set-Content -Path $urlsFile -Value $content -Encoding UTF8
    Write-Host ""
    Write-Host "==================================================" -ForegroundColor Green
    Write-Host "  DASHBOARD : $frontendUrl" -ForegroundColor Yellow
    Write-Host "  API DOCS  : $backendUrl/docs" -ForegroundColor Yellow
    Write-Host "==================================================" -ForegroundColor Green
    Write-Host "  (URL tersimpan di $urlsFile)" -ForegroundColor DarkGray
    if ($frontendUrl) { Start-Process $frontendUrl }
}

Write-Host "===== FLOOD MONITORING AUTO RUNNER =====" -ForegroundColor Green

# --- Fase awal ---
Ensure-Backend
$backend = Start-Tunnel 8000 (Join-Path $root "cf-backend.log")
if (-not $backend.Url) { Write-Host "[x] Gagal bikin tunnel backend." -ForegroundColor Red; pause; exit 1 }
Write-Host "[+] Tunnel backend: $($backend.Url)" -ForegroundColor Green

Ensure-Frontend $backend.Url
$frontend = Start-Tunnel 3000 (Join-Path $root "cf-frontend.log")
if (-not $frontend.Url) { Write-Host "[x] Gagal bikin tunnel frontend." -ForegroundColor Red; pause; exit 1 }
Write-Host "[+] Tunnel frontend: $($frontend.Url)" -ForegroundColor Green

Save-And-Open $backend.Url $frontend.Url

# --- Watchdog loop ---
Write-Host ""
Write-Host "[watchdog] Memantau service... (jangan tutup jendela ini)" -ForegroundColor DarkGray
while ($true) {
    Start-Sleep -Seconds 10

    # Backend python mati?
    if (-not (Test-Port 8000)) {
        Write-Host "[!] Backend mati, restart..." -ForegroundColor Yellow
        Ensure-Backend
    }

    # Tunnel backend mati?
    if ($backend.Proc.HasExited) {
        Write-Host "[!] Tunnel backend mati, restart..." -ForegroundColor Yellow
        $backend = Start-Tunnel 8000 (Join-Path $root "cf-backend.log")
        if ($backend.Url) {
            Ensure-Frontend $backend.Url      # URL backend baru -> restart frontend dgn env baru
            $frontend = Start-Tunnel 3000 (Join-Path $root "cf-frontend.log")
            Save-And-Open $backend.Url $frontend.Url
        }
    }

    # Frontend mati? (port)
    if (-not (Test-Port 3000)) {
        Write-Host "[!] Frontend mati, restart..." -ForegroundColor Yellow
        Ensure-Frontend $backend.Url
    }

    # Tunnel frontend mati?
    if ($frontend.Proc.HasExited) {
        Write-Host "[!] Tunnel frontend mati, restart..." -ForegroundColor Yellow
        $frontend = Start-Tunnel 3000 (Join-Path $root "cf-frontend.log")
        Save-And-Open $backend.Url $frontend.Url
    }
}

@echo off
title Flood Monitoring - STOP
echo Menghentikan Flood Monitoring System...
taskkill /F /IM cloudflared.exe >nul 2>&1
wmic process where "commandline like '%%run.ps1%%'" call terminate >nul 2>&1
wmic process where "commandline like '%%uvicorn%%main:app%%'" call terminate >nul 2>&1
wmic process where "name='node.exe' and commandline like '%%next%%'" call terminate >nul 2>&1
echo.
echo Selesai. Sistem dihentikan.
timeout /t 2 >nul

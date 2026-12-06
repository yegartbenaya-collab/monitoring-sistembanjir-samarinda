@echo off
title Flood Monitoring - Auto Runner
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run.ps1"
echo.
echo Runner berhenti. Tekan tombol apa saja untuk menutup...
pause >nul

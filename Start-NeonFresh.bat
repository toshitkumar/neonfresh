@echo off
title NeonFresh Studio - By Toshit Kumar (close window to stop)
if not defined NEONFRESH_PORT set NEONFRESH_PORT=8780

powershell -NoProfile -Command "try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:%NEONFRESH_PORT%/healthz -TimeoutSec 2 | Out-Null; exit 0}catch{exit 1}"
if %errorlevel%==0 (
    start "" http://127.0.0.1:%NEONFRESH_PORT%
    exit /b 0
)

cd /d "d:\Workshop 2\neonfresh"
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "for($i=0;$i -lt 45;$i++){try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:$env:NEONFRESH_PORT/healthz -TimeoutSec 2 | Out-Null; Start-Process http://127.0.0.1:$env:NEONFRESH_PORT; break}catch{Start-Sleep 1}}"
"d:\Workshop 2\neonclipping\.venv\Scripts\python.exe" app.py

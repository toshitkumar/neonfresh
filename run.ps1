# NeonFresh Studio Launcher (Windows) - By Toshit Kumar
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$pyExe = "d:\Workshop 2\neonclipping\.venv\Scripts\python.exe"
if (-not (Test-Path $pyExe)) {
    if (-not (Test-Path .venv\Scripts\python.exe)) {
        $py311 = "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
        if (Test-Path $py311) { & $py311 -m venv .venv } else { python -m venv .venv }
        .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    }
    $pyExe = "$PSScriptRoot\.venv\Scripts\python.exe"
}

if (-not $env:NEONFRESH_PORT) {
    $env:NEONFRESH_PORT = "8780"
}

try {
    Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$env:NEONFRESH_PORT/healthz" -TimeoutSec 2 | Out-Null
    Start-Process "http://127.0.0.1:$env:NEONFRESH_PORT"
    exit 0
} catch {}

Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile", "-Command", "for(`$i=0;`$i -lt 45;`$i++){try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:$env:NEONFRESH_PORT/healthz -TimeoutSec 2 | Out-Null; Start-Process http://127.0.0.1:$env:NEONFRESH_PORT; break}catch{Start-Sleep 1}}"
& $pyExe app.py

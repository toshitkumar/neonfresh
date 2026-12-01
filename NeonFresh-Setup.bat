@echo off
setlocal
title NeonFresh Studio - One-Click Windows Setup (By Toshit Kumar)
echo.
echo   ======================================================
echo     NEONFRESH STUDIO SETUP - BY TOSHIT KUMAR
echo     Full Video Metadata Wiper, Shield & Song Remover
echo   ======================================================
echo.
set "INSTALL_DIR=%LOCALAPPDATA%\NeonFresh"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
cd /d "%INSTALL_DIR%"

where git >nul 2>&1
if errorlevel 1 (
    echo [!] Git not found. Please install Git from https://git-scm.com/ and run again.
    pause
    exit /b 1
)

if exist "%INSTALL_DIR%\neonfresh\.git" (
    echo [+] Updating existing NeonFresh installation...
    git -C "%INSTALL_DIR%\neonfresh" pull origin main
) else (
    echo [+] Cloning NeonFresh Studio from GitHub...
    git clone https://github.com/toshitkumar/neonfresh.git "%INSTALL_DIR%\neonfresh"
)

echo [+] Launching NeonFresh Studio (http://127.0.0.1:8780)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%INSTALL_DIR%\neonfresh\run.ps1"
pause

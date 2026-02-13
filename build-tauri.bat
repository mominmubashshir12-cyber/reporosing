@echo off
REM Quick Tauri build script for DrugRepur AI

echo ============================================================
echo  DrugRepur AI - Tauri Build Script
echo ============================================================
echo.

REM Check if Rust is installed
where cargo >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Rust is not installed!
    echo Please install from: https://www.rust-lang.org/tools/install
    pause
    exit /b 1
)

REM Check if Node.js is installed
where npm >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed!
    echo Please install from: https://nodejs.org/
    pause
    exit /b 1
)

echo [1/4] Installing NPM dependencies...
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install NPM dependencies
    pause
    exit /b 1
)

echo.
echo [2/4] Checking Python bundle...
if not exist src-tauri\binaries\python\python.exe (
    echo WARNING: Python not found in src-tauri\binaries\python\
    echo Please place portable Python there before building.
    echo Download WinPython from: https://winpython.github.io/
    pause
    exit /b 1
)

echo.
echo [3/4] Building Tauri application...
call npm run tauri build
if %errorlevel% neq 0 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo [4/4] Build complete!
echo.
echo ============================================================
echo  BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Output files:
echo   - Executable: src-tauri\target\release\drugrepur-ai.exe
echo   - MSI Installer: src-tauri\target\release\bundle\msi\
echo.
echo File size: ~15-50MB (vs 500MB+ with PyInstaller)
echo.
echo ============================================================

pause

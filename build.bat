@echo off
REM Quick build script for DrugRepur AI Desktop Application

echo ============================================================
echo  DrugRepur AI - Desktop Build Script
echo ============================================================
echo.

echo [1/4] Installing PyInstaller...
pip install pyinstaller
if %errorlevel% neq 0 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

echo.
echo [2/4] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo [3/4] Building executable with PyInstaller...
pyinstaller DrugRepurAI.spec
if %errorlevel% neq 0 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo [4/4] Creating LICENSE.txt...
if not exist LICENSE.txt (
    echo MIT License - Copyright (c) 2024 DrugRepur AI > LICENSE.txt
)

echo.
echo ============================================================
echo  BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Executable location: dist\DrugRepurAI\DrugRepurAI.exe
echo.
echo Next steps:
echo   1. Test the application: cd dist\DrugRepurAI ^&^& DrugRepurAI.exe
echo   2. Create installer: Open installer.iss in Inno Setup
echo.
echo ============================================================

pause

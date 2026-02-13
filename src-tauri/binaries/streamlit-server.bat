@echo off
REM Streamlit Server Launcher for Tauri
REM This script is bundled as a sidecar binary

set SCRIPT_DIR=%~dp0
set PYTHON_EXE=%SCRIPT_DIR%python\python.exe
set APP_DIR=%SCRIPT_DIR%..\..\app

echo Starting DrugRepur AI Server...
"%PYTHON_EXE%" -m streamlit run "%APP_DIR%\app.py" --server.port=8501 --server.headless=true --browser.gatherUsageStats=false

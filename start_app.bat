@echo off
REM Windows Startup Script for Drug Repurposing AI
REM Sets environment variables to fix PyTorch threading issues

echo ===================================
echo Drug Repurposing AI - Starting...
echo ===================================

REM Set PyTorch threading environment variables
set KMP_DUPLICATE_LIB_OK=TRUE
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1

echo Environment configured for PyTorch
echo.

REM Start Streamlit
echo Starting Streamlit server...
cd /d "%~dp0"
call venv\Scripts\activate
python -m streamlit run app/app.py --server.port 8502

pause

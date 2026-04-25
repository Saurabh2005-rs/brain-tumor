@echo off
REM Brain Tumor Classification - Windows Startup Script
REM This script will run the application launcher with GPU support

cls
echo.
echo ========================================
echo Brain Tumor Classification AI System
echo ⚡ GPU Accelerated Version ⚡
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo ✓ Python found!
echo.

REM Check GPU
echo Checking GPU configuration...
python gpu_config.py --quiet >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠ GPU may not be properly configured
    echo   Run 'test_gpu.bat' to verify GPU setup
    echo.
)

REM Install dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo WARNING: Some dependencies may not have installed properly
)

echo.
echo Starting application launcher...
echo.

REM Run the launcher
python run.py

pause

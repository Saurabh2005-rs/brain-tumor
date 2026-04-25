@echo off
REM ============================================================================
REM Brain Tumor Detection Web App - Windows Startup Script
REM ============================================================================

echo.
echo ======================================================================
echo  ^| BRAIN TUMOR DETECTION WEB APP
echo ======================================================================
echo.

REM Change to project directory
cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [✓] Python found
python --version

REM Check if virtual environment exists, if not create it
if not exist venv\ (
    echo.
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [✓] Virtual environment created
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [✓] Virtual environment activated

REM Install/update dependencies
echo.
echo [INFO] Checking dependencies...
pip install --quiet --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    echo Please run: pip install -r requirements.txt
    pause
    exit /b 1
)
echo [✓] Dependencies installed

REM Create necessary directories
if not exist uploads mkdir uploads
if not exist logs mkdir logs
if not exist static\heatmaps mkdir static\heatmaps
if not exist static\reports mkdir static\reports
echo [✓] Directories ready

REM Start the app
echo.
echo ======================================================================
echo  STARTING BRAIN TUMOR DETECTION WEB APP
echo ======================================================================
echo.
echo  [INFO] Server starting on http://localhost:5000
echo  [INFO] Open browser and navigate to: http://localhost:5000
echo  [INFO] To stop: Press Ctrl+C
echo.
echo ======================================================================
echo.

python run_app.py

REM If app exits, keep window open
pause

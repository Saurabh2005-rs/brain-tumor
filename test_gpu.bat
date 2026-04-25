@echo off
REM GPU Verification Script for Windows
REM Run this to test if GPU is properly configured

cls
echo ============================================================================
echo  GPU VERIFICATION TEST
echo ============================================================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    echo Please install Python 3.8+ and add it to PATH
    pause
    exit /b 1
)

REM Run verification
echo Starting GPU verification...
echo.
python verify_gpu.py

if %errorlevel% equ 0 (
    echo.
    echo GPU verification completed successfully!
) else (
    echo.
    echo GPU verification failed. Please check the output above.
)

pause

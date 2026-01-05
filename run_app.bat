@echo off
title BEU Scrapper Pro Launcher
cls

echo ==================================================
echo          BEU Scrapper Pro Launcher
echo ==================================================

:: 1. Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found!
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b
)

:: 2. Setup Virtual Environment
if not exist ".venv" (
    echo [INFO] Creating virtual environment named .venv...
    python -m venv .venv
)

:: 3. Activate Virtual Environment
call .venv\Scripts\activate
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b
)

:: 4. Install Dependencies
echo [INFO] Checking/Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b
)

:: 5. Launch Application
echo [INFO] Launching Application...
echo.
python app_gui.py

echo.
echo Application closed.
pause

@echo off
rem DSA Academy launcher. Creates the virtual environment on first run.
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [setup] Creating virtual environment in .venv ...
    python -m venv .venv --system-site-packages
    if errorlevel 1 (
        echo [error] Could not create the virtual environment. Is Python 3.15 on PATH?
        pause
        exit /b 1
    )
    echo [setup] Installing core requirements ...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [error] Dependency installation failed. See the messages above.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" main.py %*
if errorlevel 1 pause
endlocal

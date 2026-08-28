@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo The project environment was not found.
    echo.
    echo Open PowerShell in this folder and run:
    echo   py -3.14 -m venv .venv
    echo   .\.venv\Scripts\Activate.ps1
    echo   python -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

if not exist "app.py" (
    echo app.py was not found in this folder.
    echo Keep Open_Dashboard.bat in the Hospital_Analytics_Project folder.
    echo.
    pause
    exit /b 1
)

echo Starting Hospital Operations and Revenue Analytics...
echo Your browser will open automatically.
echo Keep this window open while using the dashboard.
echo Press Ctrl+C here when you want to stop it.
echo.

".venv\Scripts\python.exe" -m streamlit run app.py

echo.
echo The dashboard has stopped.
pause


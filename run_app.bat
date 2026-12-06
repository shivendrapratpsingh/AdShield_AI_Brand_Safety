@echo off
rem ============================================================
rem  Start the AdShield web app (opens in your browser).
rem  Double-click this file. Close the window or press Ctrl+C to stop.
rem ============================================================
setlocal
cd /d "%~dp0"
title AdShield web app

if exist "venv\Scripts\python.exe" goto :run
echo AdShield is not set up yet. Running setup.bat first...
call setup.bat
if errorlevel 1 exit /b 1

:run
echo.
echo Starting AdShield at http://localhost:8501
echo Your browser will open automatically. Close this window to stop the app.
echo.
"venv\Scripts\python.exe" -m streamlit run app\app.py
if errorlevel 1 (
    echo.
    echo [ERROR] The app stopped with an error. Read the messages above.
    pause
)

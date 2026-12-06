@echo off
rem ============================================================
rem  Run the AdShield automated tests.
rem  Extra arguments go to pytest, e.g.  run_tests.bat -k compliance
rem ============================================================
setlocal
cd /d "%~dp0"

if exist "venv\Scripts\python.exe" goto :run
echo AdShield is not set up yet. Double-click setup.bat first.
if not defined CI pause
exit /b 1

:run
"venv\Scripts\python.exe" -m pip install -r requirements-dev.txt --quiet
"venv\Scripts\python.exe" -m pytest %*
set "RESULT=%ERRORLEVEL%"
echo.
if not defined CI pause
exit /b %RESULT%

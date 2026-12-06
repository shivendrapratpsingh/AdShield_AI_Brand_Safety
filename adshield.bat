@echo off
rem ============================================================
rem  AdShield terminal tool for Windows.
rem    adshield.bat poster.jpg
rem    adshield.bat ads\*.png --json
rem    adshield.bat --text "Lose 10 kg in 7 days!"
rem    adshield.bat --text "..." --rules-only
rem  Exit code: 0 Safe, 1 Needs Review, 2 Unsafe, 3 unreadable input
rem ============================================================
setlocal
set "ADSHIELD_HOME=%~dp0"
set "VPY=%ADSHIELD_HOME%venv\Scripts\python.exe"
rem UTF-8 output, so results saved to a file keep characters like the rupee sign
set "PYTHONUTF8=1"

if exist "%VPY%" goto :ready
echo AdShield is not set up yet. Double-click setup.bat first.
exit /b 3

:ready
if "%~1"=="" goto :usage
"%VPY%" "%ADSHIELD_HOME%cli.py" %*
exit /b %ERRORLEVEL%

:usage
"%VPY%" "%ADSHIELD_HOME%cli.py" --help
echo.
echo Examples:
echo   adshield.bat poster.jpg
echo   adshield.bat ads\*.png --json
echo   adshield.bat --text "Lose 10 kg in 7 days!"
echo   adshield.bat --text "Clinically proven formula" --rules-only
echo.
echo Tip: drag ad images onto check_ad.bat to check them without typing.
echo.
pause
exit /b 0

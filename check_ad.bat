@echo off
rem ============================================================
rem  Drag one or more ad images onto this file to check them.
rem  The results stay on screen until you press a key.
rem ============================================================
setlocal
title AdShield check

if not "%~1"=="" goto :check
echo Drag one or more ad images (JPG / PNG) onto check_ad.bat to check them.
echo.
echo To check ad text, or for more options, use adshield.bat in a Command Prompt:
echo   adshield.bat --text "Lose 10 kg in 7 days!"
echo.
pause
exit /b 0

:check
call "%~dp0adshield.bat" %*
set "RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %RESULT%

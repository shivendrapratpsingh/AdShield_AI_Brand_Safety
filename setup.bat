@echo off
rem ============================================================
rem  AdShield one-time setup for Windows.
rem  Double-click this file, or run it from a Command Prompt.
rem  - checks for Python 3.10+
rem  - creates a virtual environment in .\venv
rem  - installs the Python packages
rem  - checks for Tesseract OCR (offers to install it with winget)
rem  - downloads the AI model (about 500 MB, one time)
rem ============================================================
setlocal
cd /d "%~dp0"
title AdShield setup

echo.
echo ============================================
echo   AdShield setup
echo ============================================
echo.

rem ---- 1. Python 3.10 or newer -------------------------------
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PY=python"
if not defined PY goto :no_python
echo [1/4] Python found:
%PY% --version

rem ---- 2. Virtual environment --------------------------------
if exist "venv\Scripts\python.exe" goto :venv_ready
echo.
echo [2/4] Creating virtual environment in venv\ ...
%PY% -m venv venv
if errorlevel 1 goto :fail
:venv_ready
set "VPY=%CD%\venv\Scripts\python.exe"

rem ---- 3. Python packages ------------------------------------
echo.
echo [3/4] Installing Python packages. The first time this takes several minutes (PyTorch is large)...
"%VPY%" -m pip install --upgrade pip --quiet
"%VPY%" -m pip install -r requirements.txt
if errorlevel 1 goto :fail

rem ---- 4. Tesseract OCR --------------------------------------
echo.
echo [4/4] Checking for Tesseract OCR (reads the text in ad images)...
call :find_tesseract
if defined TESS goto :tess_ok

echo     Tesseract OCR is not installed.
where winget >nul 2>&1
if errorlevel 1 goto :tess_manual
choice /c YN /m "    Install it now with winget"
if errorlevel 2 goto :tess_manual
winget install --id UB-Mannheim.TesseractOCR -e --accept-source-agreements --accept-package-agreements
call :find_tesseract
if defined TESS goto :tess_ok

:tess_manual
echo.
echo     [!] Install Tesseract OCR from:
echo         https://github.com/UB-Mannheim/tesseract/wiki
echo     Keep the default install folder. Until then AdShield can still check
echo     ad TEXT (adshield.bat --text "...") but not ad IMAGES.
goto :model

:tess_ok
echo     Tesseract found: %TESS%

rem ---- AI model (one-time download) --------------------------
:model
echo.
echo Downloading the AI model (about 500 MB, one time only)...
"%VPY%" -c "from ethics_engine.inference import get_classifier; get_classifier(); print('    AI model ready.')"
if errorlevel 1 (
    echo     [!] The model could not be downloaded now. It will download on first use.
)

echo.
echo ============================================
echo   Setup complete.
echo.
echo   Web app:   double-click run_app.bat
echo   Terminal:  adshield.bat poster.jpg
echo              adshield.bat --text "Lose 10 kg in 7 days!"
echo   Or drag ad images onto check_ad.bat
echo ============================================
echo.
if not defined CI pause
exit /b 0

rem ---- helpers -----------------------------------------------
:find_tesseract
set "TESS="
for /f "delims=" %%T in ('where tesseract 2^>nul') do if not defined TESS set "TESS=%%T"
if not defined TESS if exist "%ProgramFiles%\Tesseract-OCR\tesseract.exe" set "TESS=%ProgramFiles%\Tesseract-OCR\tesseract.exe"
if not defined TESS if exist "%ProgramFiles(x86)%\Tesseract-OCR\tesseract.exe" set "TESS=%ProgramFiles(x86)%\Tesseract-OCR\tesseract.exe"
if not defined TESS if exist "%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe" set "TESS=%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"
exit /b 0

:no_python
echo [ERROR] Python 3.10 or newer was not found.
echo         Install it from https://www.python.org/downloads/
echo         and tick "Add python.exe to PATH" in the installer, then run setup.bat again.
goto :fail_end

:fail
echo.
echo [ERROR] Setup did not finish. Read the messages above for the cause.

:fail_end
echo.
if not defined CI pause
exit /b 1

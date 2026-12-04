@echo off
title install - Setup & Installer
cd /d "%~dp0"

echo ==========================================
echo    Badge Spoofer Install - Command Prompt Setup
echo ==========================================
echo.

:: Check for Python installation
py --version >nul 2>&1
if %errorlevel% equ 0 (
    set "PY_CMD=py -3"
    goto found_python
)

python --version >nul 2>&1
if %errorlevel% equ 0 (
    set "PY_CMD=python"
    goto found_python
)

echo [!] Python 3 was not found on your system PATH.
echo Please install Python 3.9+ from https://www.python.org/ and check the box 
echo that says "Add python.exe to PATH" during installation.
goto error_exit

:found_python
echo [+] Found Python runtime. Checking folder structure...

:: Create necessary folders if they don't exist
if not exist "lib" mkdir lib
if not exist "Watcher" mkdir Watcher
if not exist "Streamer" mkdir Streamer
if not exist "data" mkdir data

echo [+] Installing required Python packages (websockets, davey)...
%PY_CMD% -m pip install --upgrade pip --quiet
%PY_CMD% -m pip install websockets davey --quiet

echo.
echo ==========================================
echo           Setup Completed!
echo ==========================================
echo Launching Saltyy Utility...
echo.

%PY_CMD% spoofer.py
goto end

:error_exit
echo.
echo Setup failed. Press any key to exit.
pause >nul

:end
pause
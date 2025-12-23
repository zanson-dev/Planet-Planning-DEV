@echo off
setlocal

set "ROOT=%~dp0"
cd /d "%ROOT%..\\.."

set "LOG_DIR=%LOG_DIR%"
if "%LOG_DIR%"=="" set "LOG_DIR=%CD%\\shell\\logs"
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
for /f "tokens=1-4 delims=/ " %%a in ("%date%") do set "LOG_DATE=%%d%%b%%c"
for /f "tokens=1-3 delims=:." %%a in ("%time%") do set "LOG_TIME=%%a%%b%%c"
set "LOG_FILE=%LOG_DIR%\\start-%LOG_DATE%-%LOG_TIME%.log"
echo Logging to %LOG_FILE%



if "%CI_ONLY%"=="1" (
  echo CI-only mode; skipping server start.
  exit /b 0
)

set "VENV_DIR=%VENV_DIR%"
if "%VENV_DIR%"=="" set "VENV_DIR=%CD%\\.venv"
set "VENV_PY=%VENV_DIR%\\Scripts\\python.exe"
if exist "%VENV_PY%" (
  set "PYTHON_BIN=%VENV_PY%"
) else (
  set "PYTHON_BIN=%PYTHON_BIN%"
  if "%PYTHON_BIN%"=="" set "PYTHON_BIN=python"
)
where %PYTHON_BIN% >nul 2>nul || (
  echo Python not found. Install Python or set PYTHON_BIN.
  exit /b 1
)

set "DENO_BIN=%DENO_BIN%"
if "%DENO_BIN%"=="" set "DENO_BIN=deno"
where %DENO_BIN% >nul 2>nul || (
  echo Deno not found. Install Deno or set DENO_BIN.
  exit /b 1
)

set "FLASK_HOST=%FLASK_HOST%"
if "%FLASK_HOST%"=="" set "FLASK_HOST=127.0.0.1"
set "FLASK_PORT=%FLASK_PORT%"
if "%FLASK_PORT%"=="" set "FLASK_PORT=5000"
set "DENO_HOST=%DENO_HOST%"
if "%DENO_HOST%"=="" set "DENO_HOST=127.0.0.1"
set "DENO_PORT=%DENO_PORT%"
if "%DENO_PORT%"=="" set "DENO_PORT=8000"

for /f "usebackq delims=" %%p in (`powershell -NoProfile -Command "$env:SERVER_GATE='%FLASK_PORT%'; $env:SERVER_PATH='%FLASK_HOST%'; $p=Start-Process -FilePath '%PYTHON_BIN%' -ArgumentList 'run.py' -WorkingDirectory '%CD%' -PassThru; $p.Id"`) do set "FLASK_PID=%%p"

set "SERVER_GATE=%DENO_PORT%"
set "SERVER_PATH=%DENO_HOST%"
set "FLASK_HOST=%FLASK_HOST%"
set "FLASK_PORT=%FLASK_PORT%"
%DENO_BIN% run --allow-net --allow-read --allow-env app/deno_server.ts >> "%LOG_FILE%" 2>&1

if not "%FLASK_PID%"=="" taskkill /f /pid %FLASK_PID% >nul 2>nul

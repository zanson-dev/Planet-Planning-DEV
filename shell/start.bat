@echo off
setlocal

set "ROOT=%~dp0"
cd /d "%ROOT%"

set "PYTHON_BIN=%PYTHON_BIN%"
if "%PYTHON_BIN%"=="" set "PYTHON_BIN=python"
where %PYTHON_BIN% >nul 2>nul || set "PYTHON_BIN=python3"
where %PYTHON_BIN% >nul 2>nul || (
  echo Python not found. Install python3 or set PYTHON_BIN.
  exit /b 1
)

set "VENV_DIR=%VENV_DIR%"
if "%VENV_DIR%"=="" set "VENV_DIR=.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"
if not exist "%VENV_PY%" (
  %PYTHON_BIN% -m venv "%VENV_DIR%"
)

if "%VENV_SKIP_INSTALL%"=="1" (
  echo Skipping dependency install (VENV_SKIP_INSTALL=1).
) else (
  "%VENV_PY%" -m pip install -r requirements.txt
)

if "%CI_ONLY%"=="1" (
  echo CI-only mode; skipping server start.
  exit /b 0
)

set "DENO_BIN=%DENO_BIN%"
if "%DENO_BIN%"=="" set "DENO_BIN=deno"
where %DENO_BIN% >nul 2>nul || (
  echo Deno not found. Install Deno or set DENO_BIN.
  exit /b 1
)

%DENO_BIN% run --allow-net --allow-read --allow-env app/deno_server.ts

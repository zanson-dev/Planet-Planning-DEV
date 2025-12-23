@echo off
setlocal

rem Double-click launcher for Windows File Explorer; runs the WSL start.sh.
set "SCRIPT_DIR=%~dp0"

for /f "usebackq delims=" %%i in (`wsl.exe wslpath -a "%SCRIPT_DIR%scripts\\start.sh"`) do set "WSL_START=%%i"

if "%WSL_START%"=="" (
  echo Failed to resolve WSL path for start.sh.
  exit /b 1
)

wsl.exe -e bash -lc "chmod +x \"%WSL_START%\"; \"%WSL_START%\""

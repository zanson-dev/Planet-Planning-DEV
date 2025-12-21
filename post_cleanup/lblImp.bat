@echo off
setlocal
if "%GITLAB_TOKEN%"=="" (
  echo Set GITLAB_TOKEN to a PAT with api scope.
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0lblImp.ps1"

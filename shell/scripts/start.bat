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
<<<<<<< Updated upstream
<<<<<<< Updated upstream
set "DENO_HOST=%DENO_HOST%"
if "%DENO_HOST%"=="" set "DENO_HOST=127.0.0.1"
set "DENO_PORT=%DENO_PORT%"
if "%DENO_PORT%"=="" set "DENO_PORT=8000"
=======
=======
>>>>>>> Stashed changes
set "APP_DEBUG=%APP_DEBUG%"
if "%APP_DEBUG%"=="" set "APP_DEBUG=%DEBUG%"
if "%APP_DEBUG%"=="" set "APP_DEBUG=%IS_DEBUG%"
if "%APP_DEBUG%"=="" set "APP_DEBUG=0"
<<<<<<< Updated upstream
>>>>>>> Stashed changes
=======
>>>>>>> Stashed changes

set "DOTENV_FILE=%DOTENV_FILE%"
if "%DOTENV_FILE%"=="" set "DOTENV_FILE=%CD%\\.env"
if exist "%DOTENV_FILE%" (
  for /f "usebackq delims=" %%A in (`powershell -NoProfile -Command "$repoRoot='%CD%'; $allowed=@('APP_DEBUG','DEBUG','SECRET_KEY','ALLOW_UNSAFE_WERKZEUG','SERVER_GATE','SERVER_PATH','FEATURE_PROFILE','FEATURE_DASHBOARDS_ENABLED','FEATURE_INVOICES_ENABLED','FEATURE_PPP_ENABLED','FEATURE_LOGGING_ENABLED','FEATURE_CLIENTS_ENABLED','ENABLE_SOCKET','ENABLE_WORKERS','ENABLE_LOGGING_INIT','ENABLE_DB_INIT','ENABLE_DB_MIGRATIONS','LOGGING_ENABLED','LOGGING_MODE','LOG_RETENTION_DAYS','LOG_ASYNC','UI_EVENT_LOGGING_ENABLED','PROJECT_ACCOUNT_AUTO_CREATE','PROJECT_ACCOUNT_START_AT','PYTHON_BIN','CI_ONLY','VENV_SKIP_INSTALL','FLASK_HOST','FLASK_PORT','LLM_FORMAT','LLM_ENDPOINT','LLM_MODEL','LLM_TIMEOUT_SEC','PPP_LLM_FORMAT','PPP_LLM_ENDPOINT','PPP_LLM_MODEL'); $dotenv=if($env:DOTENV_FILE){$env:DOTENV_FILE}else{Join-Path $repoRoot '.env'}; if(Test-Path $dotenv){Get-Content $dotenv | ForEach-Object { $line=$_ -replace '#.*$',''; $line=$line.Trim(); if(-not $line){return}; $parts=$line -split '=',2; if($parts.Count -lt 2){return}; $key=$parts[0].Trim(); $value=$parts[1].Trim().Trim('\"'); if($allowed -contains $key -and -not (Test-Path ('Env:' + $key)) -and $value){ Write-Output ($key + '=' + $value); if($key -eq 'DEBUG'){ Write-Output ('APP_DEBUG=' + $value) } }; if($value -like '*.json'){ $base=[System.IO.Path]::GetFileName($value); $name=[System.IO.Path]::GetFileNameWithoutExtension($base); $name=($name -replace '[^A-Za-z0-9]','_').ToUpper(); $jsonKey=$name + '_JSON'; if([System.IO.Path]::IsPathRooted($value)){ $abs=$value } else { $abs=Join-Path $repoRoot $value }; Write-Output ($jsonKey + '=' + $abs) } } }"`) do set "%%A"
)

<<<<<<< Updated upstream
<<<<<<< Updated upstream
for /f "usebackq delims=" %%p in (`powershell -NoProfile -Command "$env:SERVER_GATE='%FLASK_PORT%'; $env:SERVER_PATH='%FLASK_HOST%'; $p=Start-Process -FilePath '%PYTHON_BIN%' -ArgumentList 'run.py' -WorkingDirectory '%CD%' -PassThru; $p.Id"`) do set "FLASK_PID=%%p"

set "SERVER_GATE=%DENO_PORT%"
set "SERVER_PATH=%DENO_HOST%"
set "FLASK_HOST=%FLASK_HOST%"
set "FLASK_PORT=%FLASK_PORT%"
%DENO_BIN% run --allow-net --allow-read --allow-env app/deno_server.ts >> "%LOG_FILE%" 2>&1

if not "%FLASK_PID%"=="" taskkill /f /pid %FLASK_PID% >nul 2>nul
=======
=======
>>>>>>> Stashed changes
if "%LLM_ENDPOINT%"=="" if not "%PPP_LLM_ENDPOINT%"=="" set "LLM_ENDPOINT=%PPP_LLM_ENDPOINT%"
if "%LLM_MODEL%"=="" if not "%PPP_LLM_MODEL%"=="" set "LLM_MODEL=%PPP_LLM_MODEL%"
if "%LLM_FORMAT%"=="" if not "%PPP_LLM_FORMAT%"=="" set "LLM_FORMAT=%PPP_LLM_FORMAT%"

set "SERVER_GATE=%FLASK_PORT%"
set "SERVER_PATH=%FLASK_HOST%"
set "APP_DEBUG=%APP_DEBUG%"
%PYTHON_BIN% run.py >> "%LOG_FILE%" 2>&1
>>>>>>> Stashed changes

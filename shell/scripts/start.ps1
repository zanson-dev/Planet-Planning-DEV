$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $Root "..\\..")
Set-Location $RepoRoot

$LogDir = if ($env:LOG_DIR) { $env:LOG_DIR } else { Join-Path $RepoRoot "shell\\logs" }
New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
$LogFile = if ($env:LOG_FILE) { $env:LOG_FILE } else { Join-Path $LogDir ("start-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".log") }
Start-Transcript -Path $LogFile -Append | Out-Null



if ($env:CI_ONLY -eq "1") {
  Write-Host "CI-only mode; skipping server start."
  exit 0
}

$VenvDir = if ($env:VENV_DIR) { $env:VENV_DIR } else { Join-Path $RepoRoot ".venv" }
$VenvPy = Join-Path $VenvDir "Scripts\\python.exe"
if (Test-Path $VenvPy) {
  $PyBin = $VenvPy
} else {
  $PyBin = if ($env:PYTHON_BIN) { $env:PYTHON_BIN } else { "python" }
}
if (-not (Get-Command $PyBin -ErrorAction SilentlyContinue)) {
  Write-Error "Python not found. Install Python or set PYTHON_BIN."
  exit 1
}

$DenoBin = if ($env:DENO_BIN) { $env:DENO_BIN } else { "deno" }
if (-not (Get-Command $DenoBin -ErrorAction SilentlyContinue)) {
  Write-Error "Deno not found. Install Deno or set DENO_BIN."
  exit 1
}

$FlaskHost = if ($env:FLASK_HOST) { $env:FLASK_HOST } else { "127.0.0.1" }
$FlaskPort = if ($env:FLASK_PORT) { $env:FLASK_PORT } else { "5000" }
<<<<<<< Updated upstream
<<<<<<< Updated upstream
$DenoHost = if ($env:DENO_HOST) { $env:DENO_HOST } else { "127.0.0.1" }
$DenoPort = if ($env:DENO_PORT) { $env:DENO_PORT } else { "8000" }
=======
=======
>>>>>>> Stashed changes
$AppDebug = if ($env:APP_DEBUG) { $env:APP_DEBUG } elseif ($env:DEBUG) { $env:DEBUG } elseif ($env:IS_DEBUG) { $env:IS_DEBUG } else { "0" }
$allowedKeys = @(
  "APP_DEBUG","DEBUG","SECRET_KEY","ALLOW_UNSAFE_WERKZEUG","SERVER_GATE","SERVER_PATH",
  "FEATURE_PROFILE","FEATURE_DASHBOARDS_ENABLED","FEATURE_INVOICES_ENABLED","FEATURE_PPP_ENABLED",
  "FEATURE_LOGGING_ENABLED","FEATURE_CLIENTS_ENABLED","ENABLE_SOCKET","ENABLE_WORKERS",
  "ENABLE_LOGGING_INIT","ENABLE_DB_INIT","ENABLE_DB_MIGRATIONS","LOGGING_ENABLED","LOGGING_MODE",
  "LOG_RETENTION_DAYS","LOG_ASYNC","UI_EVENT_LOGGING_ENABLED","PROJECT_ACCOUNT_AUTO_CREATE",
  "PROJECT_ACCOUNT_START_AT","PYTHON_BIN","CI_ONLY","VENV_SKIP_INSTALL","FLASK_HOST","FLASK_PORT",
  "LLM_FORMAT","LLM_ENDPOINT","LLM_MODEL","LLM_TIMEOUT_SEC","PPP_LLM_FORMAT","PPP_LLM_ENDPOINT","PPP_LLM_MODEL"
)
<<<<<<< Updated upstream
>>>>>>> Stashed changes
=======
>>>>>>> Stashed changes

$dotenvFile = if ($env:DOTENV_FILE) { $env:DOTENV_FILE } else { Join-Path $RepoRoot ".env" }
if (Test-Path $dotenvFile) {
  Get-Content $dotenvFile | ForEach-Object {
    $line = $_ -replace "#.*$", ""
    $line = $line.Trim()
    if (-not $line) { return }
    $parts = $line -split "=", 2
    if ($parts.Count -lt 2) { return }
    $key = $parts[0].Trim()
    $value = $parts[1].Trim().Trim('"')
    if ($allowedKeys -contains $key -and -not (Test-Path "Env:$key") -and $value) {
      Set-Item -Path "Env:$key" -Value $value
      if ($key -eq "DEBUG" -and -not (Test-Path "Env:APP_DEBUG")) {
        Set-Item -Path "Env:APP_DEBUG" -Value $value
      }
    }
    if ($value -like "*.json") {
      $base = [System.IO.Path]::GetFileName($value)
      $name = [System.IO.Path]::GetFileNameWithoutExtension($base)
      $name = ($name -replace "[^A-Za-z0-9]", "_").ToUpper()
      $key = "${name}_JSON"
      if ([System.IO.Path]::IsPathRooted($value)) {
        $abs = $value
      } else {
        $abs = Join-Path $RepoRoot $value
      }
      Set-Item -Path "Env:$key" -Value $abs
      Write-Host "export $key=$abs"
    }
  }
}

if (-not $env:LLM_ENDPOINT -and $env:PPP_LLM_ENDPOINT) { $env:LLM_ENDPOINT = $env:PPP_LLM_ENDPOINT }
if (-not $env:LLM_MODEL -and $env:PPP_LLM_MODEL) { $env:LLM_MODEL = $env:PPP_LLM_MODEL }
if (-not $env:LLM_FORMAT -and $env:PPP_LLM_FORMAT) { $env:LLM_FORMAT = $env:PPP_LLM_FORMAT }

$env:SERVER_GATE = $FlaskPort
$env:SERVER_PATH = $FlaskHost
<<<<<<< Updated upstream
<<<<<<< Updated upstream
$flaskProc = Start-Process -FilePath $PyBin -ArgumentList "run.py" -WorkingDirectory $RepoRoot -PassThru -WindowStyle Hidden

$env:SERVER_GATE = $DenoPort
$env:SERVER_PATH = $DenoHost
$env:FLASK_HOST = $FlaskHost
$env:FLASK_PORT = $FlaskPort

=======
$env:APP_DEBUG = $AppDebug
>>>>>>> Stashed changes
=======
$env:APP_DEBUG = $AppDebug
>>>>>>> Stashed changes
try {
  & $DenoBin run --allow-net --allow-read --allow-env app/deno_server.ts
} finally {
  Write-Host "Stopping Flask PID $($flaskProc.Id)"
  if ($flaskProc -and -not $flaskProc.HasExited) {
    Stop-Process -Id $flaskProc.Id -Force
  }
  Stop-Transcript | Out-Null
}

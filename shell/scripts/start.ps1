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
$DenoHost = if ($env:DENO_HOST) { $env:DENO_HOST } else { "127.0.0.1" }
$DenoPort = if ($env:DENO_PORT) { $env:DENO_PORT } else { "8000" }

$dotenvFile = if ($env:DOTENV_FILE) { $env:DOTENV_FILE } else { Join-Path $RepoRoot ".env" }
if (Test-Path $dotenvFile) {
  Get-Content $dotenvFile | ForEach-Object {
    $line = $_ -replace "#.*$", ""
    $line = $line.Trim()
    if (-not $line) { return }
    $parts = $line -split "=", 2
    if ($parts.Count -lt 2) { return }
    $value = $parts[1].Trim().Trim('"')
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

$env:SERVER_GATE = $FlaskPort
$env:SERVER_PATH = $FlaskHost
$flaskProc = Start-Process -FilePath $PyBin -ArgumentList "run.py" -WorkingDirectory $RepoRoot -PassThru -WindowStyle Hidden

$env:SERVER_GATE = $DenoPort
$env:SERVER_PATH = $DenoHost
$env:FLASK_HOST = $FlaskHost
$env:FLASK_PORT = $FlaskPort

try {
  & $DenoBin run --allow-net --allow-read --allow-env app/deno_server.ts
} finally {
  Write-Host "Stopping Flask PID $($flaskProc.Id)"
  if ($flaskProc -and -not $flaskProc.HasExited) {
    Stop-Process -Id $flaskProc.Id -Force
  }
  Stop-Transcript | Out-Null
}

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$PythonBin = if ($env:PYTHON_BIN) { $env:PYTHON_BIN } else { "python" }
if (-not (Get-Command $PythonBin -ErrorAction SilentlyContinue)) {
  $PythonBin = "python3"
}
if (-not (Get-Command $PythonBin -ErrorAction SilentlyContinue)) {
  Write-Error "Python not found. Install python3 or set PYTHON_BIN."
  exit 1
}

$VenvDir = if ($env:VENV_DIR) { $env:VENV_DIR } else { ".venv" }
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
  & $PythonBin -m venv $VenvDir
}

if ($env:VENV_SKIP_INSTALL -ne "1") {
  & $VenvPy -m pip install -r requirements.txt
} else {
  Write-Host "Skipping dependency install (VENV_SKIP_INSTALL=1)."
}

if ($env:CI_ONLY -eq "1") {
  Write-Host "CI-only mode; skipping server start."
  exit 0
}

$DenoBin = if ($env:DENO_BIN) { $env:DENO_BIN } else { "deno" }
if (-not (Get-Command $DenoBin -ErrorAction SilentlyContinue)) {
  Write-Error "Deno not found. Install Deno or set DENO_BIN."
  exit 1
}

& $DenoBin run --allow-net --allow-read --allow-env app/deno_server.ts

#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

is_linux=0
case "$(uname -s 2>/dev/null)" in
  Linux*) is_linux=1 ;;
esac

export REPO_ROOT

run_bash() {
  local log_dir log_file error_regex pause_on_error

  log_dir="${LOG_DIR:-$REPO_ROOT/shell/logs/debug}"
  mkdir -p "$log_dir"
  log_file="${LOG_FILE:-$log_dir/debugger-$(date +%Y%m%d-%H%M%S).log}"

  export LOG_DIR="$log_dir"
  export LOG_FILE="$log_file"
  export IS_DEBUG=1
  export IS_TEST="${IS_TEST:-0}"
  export IS_BUILD="${IS_BUILD:-0}"
  export IS_PROD="${IS_PROD:-0}"
  if [ -d "$HOME/.deno/bin" ]; then
    export DENO_INSTALL="${DENO_INSTALL:-$HOME/.deno}"
    export PATH="$DENO_INSTALL/bin:$PATH"
  fi

  printf 'debugger: log file %s\n' "$log_file" | tee -a "$log_file"

  if ! bash "$REPO_ROOT/shell/install.sh" --check >/dev/null 2>&1; then
    printf 'debugger: install check failed; running install\n' | tee -a "$log_file"
    bash "$REPO_ROOT/App.sh" --install
    if ! bash "$REPO_ROOT/shell/install.sh" --check >/dev/null 2>&1; then
      printf 'debugger: install check failed after install\n' | tee -a "$log_file"
      exit 1
    fi
    printf 'debugger: install check passed after install\n' | tee -a "$log_file"
  else
    printf 'debugger: install check ok\n' | tee -a "$log_file"
  fi

  export IS_INSTALLED=1

  error_regex="${DEBUG_ERROR_REGEX:-Traceback|Exception|ERROR|Error:|FATAL|CRITICAL}"
  pause_on_error="${PAUSE_ON_ERROR:-1}"

  set +e
  bash "$REPO_ROOT/App.sh" 2>&1 | while IFS= read -r line; do
    printf '%s\n' "$line"
    if [ -n "$error_regex" ] && printf '%s' "$line" | grep -E -q "$error_regex"; then
      printf 'debugger: error pattern matched: %s\n' "$line" >&2
      if [ "$pause_on_error" = "1" ] && [ -r /dev/tty ]; then
        printf 'Paused due to error. Press Enter to continue...' > /dev/tty
        read -r _ < /dev/tty
      fi
    fi
  done
  status=${PIPESTATUS[0]}
  set -e
  exit "$status"
}

run_powershell() {
  local ps_bin

  if command -v pwsh >/dev/null 2>&1; then
    ps_bin="pwsh"
  elif command -v powershell >/dev/null 2>&1; then
    ps_bin="powershell"
  else
    echo "PowerShell not found; cannot run debugger on this platform." >&2
    exit 1
  fi

  local ps_script
  ps_script="$(cat <<'PS'
$ErrorActionPreference = "Stop"

$repoRoot = $env:REPO_ROOT
if (-not $repoRoot) {
  $repoRoot = (Get-Location).Path
}

$logDir = if ($env:LOG_DIR) { $env:LOG_DIR } else { Join-Path $repoRoot "shell\\logs\\debug" }
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$logFile = if ($env:LOG_FILE) { $env:LOG_FILE } else { Join-Path $logDir ("debugger-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".log") }

$env:LOG_DIR = $logDir
$env:LOG_FILE = $logFile
$env:IS_DEBUG = "1"
$env:IS_TEST = if ($env:IS_TEST) { $env:IS_TEST } else { "0" }
$env:IS_BUILD = if ($env:IS_BUILD) { $env:IS_BUILD } else { "0" }
$env:IS_PROD = if ($env:IS_PROD) { $env:IS_PROD } else { "0" }
$denoInstall = if ($env:DENO_INSTALL) { $env:DENO_INSTALL } else { Join-Path $HOME ".deno" }
if (Test-Path (Join-Path $denoInstall "bin\\deno") -or (Test-Path (Join-Path $denoInstall "bin/deno"))) {
  $env:DENO_INSTALL = $denoInstall
  $env:PATH = (Join-Path $denoInstall "bin") + ";" + $env:PATH
}

Write-Host ("debugger: log file " + $logFile)
Add-Content -Path $logFile -Value ("debugger: log file " + $logFile)

$bash = Get-Command bash -ErrorAction SilentlyContinue
if (-not $bash) {
  throw "bash not found; install Git Bash or WSL and ensure bash is on PATH."
}

& bash "$repoRoot/shell/install.sh" --check | Out-Null
if ($LASTEXITCODE -ne 0) {
  Write-Host "debugger: install check failed; running install"
  Add-Content -Path $logFile -Value "debugger: install check failed; running install"
  & bash "$repoRoot/App.sh" --install
  if ($LASTEXITCODE -ne 0) {
    throw "install failed"
  }
  & bash "$repoRoot/shell/install.sh" --check | Out-Null
  if ($LASTEXITCODE -ne 0) {
    throw "install check failed after install"
  }
  Write-Host "debugger: install check passed after install"
  Add-Content -Path $logFile -Value "debugger: install check passed after install"
} else {
  Write-Host "debugger: install check ok"
  Add-Content -Path $logFile -Value "debugger: install check ok"
}

$env:IS_INSTALLED = "1"

$errorRegex = if ($env:DEBUG_ERROR_REGEX) { $env:DEBUG_ERROR_REGEX } else { "Traceback|Exception|ERROR|Error:|FATAL|CRITICAL" }
$pauseOnError = if ($env:PAUSE_ON_ERROR) { $env:PAUSE_ON_ERROR } else { "1" }

& bash "$repoRoot/App.sh" 2>&1 | ForEach-Object {
  $line = $_
  Write-Host $line
  if ($line -match $errorRegex) {
    Write-Warning ("debugger: error pattern matched: " + $line)
    if ($pauseOnError -eq "1") {
      Read-Host "Paused due to error. Press Enter to continue..."
    }
  }
}
PS
)"

  "$ps_bin" -NoProfile -ExecutionPolicy Bypass -Command "$ps_script"
}

if [ "$is_linux" = "1" ]; then
  run_bash
else
  run_powershell
fi

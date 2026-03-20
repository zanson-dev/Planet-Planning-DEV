#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

FLASK_PORT="${FLASK_PORT:-5000}"
<<<<<<< Updated upstream
DENO_PORT="${DENO_PORT:-8000}"
=======
WINDOWS_REPO_ROOT=""
if command -v wslpath >/dev/null 2>&1; then
  WINDOWS_REPO_ROOT="$(wslpath -w "$REPO_ROOT" 2>/dev/null || true)"
fi
>>>>>>> Stashed changes

get_pids_for_port() {
  local port="$1"
  local pids=""

  if command -v ss >/dev/null 2>&1; then
    pids="$(ss -ltnp 2>/dev/null | awk -v p=":$port" '$1=="LISTEN" && $4 ~ p {for (i=1;i<=NF;i++) if ($i ~ /pid=/){match($i,/pid=([0-9]+)/,m); if (m[1]) print m[1]}}')"
  elif command -v lsof >/dev/null 2>&1; then
    pids="$(lsof -n -P -iTCP:"$port" -sTCP:LISTEN 2>/dev/null | awk 'NR>1 {print $2}')"
  elif command -v netstat >/dev/null 2>&1; then
    pids="$(netstat -ltnp 2>/dev/null | awk -v p=":$port" '$4 ~ p {split($7,a,"/"); if (a[1] != "-") print a[1]}')"
  fi

  printf '%s\n' "$pids"
}

get_cmdline() {
  local pid="$1"
  if [ -r "/proc/$pid/cmdline" ]; then
    tr '\0' ' ' < "/proc/$pid/cmdline"
  else
    ps -p "$pid" -o command= 2>/dev/null || true
  fi
}

is_expected_proc() {
  local role="$1"
  local pid="$2"
  local cmd

  cmd="$(get_cmdline "$pid")"
  if [ -z "$cmd" ]; then
    return 1
  fi

  case "$role" in
    flask)
      if [[ "$cmd" == *"run.py"* ]] && [[ "$cmd" == *"$REPO_ROOT"* ]]; then
        return 0
      fi
      ;;
    deno)
      if [[ "$cmd" == *"deno_server.ts"* ]] && [[ "$cmd" == *"$REPO_ROOT"* ]]; then
        return 0
      fi
      ;;
  esac
  return 1
}

<<<<<<< Updated upstream
flask_pids="$(get_pids_for_port "$FLASK_PORT")"
deno_pids="$(get_pids_for_port "$DENO_PORT")"

is_running=0
if [ -n "$flask_pids$deno_pids" ]; then
  is_running=1
fi

if [ "$is_running" -eq 0 ]; then
  echo "No Flask/Deno servers running."
=======
find_windows_runpy_pids() {
  if [ -z "$WINDOWS_REPO_ROOT" ] || ! command -v cmd.exe >/dev/null 2>&1; then
    return 0
  fi

  local ps_cmd
  ps_cmd="\$repo = \$env:WINDOWS_REPO_ROOT; Get-CimInstance Win32_Process | Where-Object { \$_.Name -eq 'python.exe' -and \$_.CommandLine -like '*run.py*' -and \$_.CommandLine -like \"*\$repo*\" } | ForEach-Object { Write-Output \$_.ProcessId }"
  WINDOWS_REPO_ROOT="$WINDOWS_REPO_ROOT" cmd.exe /c powershell -NoProfile -Command "$ps_cmd" 2>/dev/null | tr -d '\r'
}

flask_pids="$(get_pids_for_port "$FLASK_PORT")"
windows_pids="$(find_windows_runpy_pids || true)"

if [ -z "$flask_pids" ] && [ -z "$windows_pids" ]; then
  echo "No Flask server running."
>>>>>>> Stashed changes
  exit 0
fi

all_pids="$(printf '%s\n%s\n' "$flask_pids" "$deno_pids" | awk 'NF' | sort -u)"

while IFS= read -r pid; do
  [ -z "$pid" ] && continue
  role="flask"
  if printf '%s\n' "$deno_pids" | awk -v p="$pid" '$0==p {found=1} END {exit !found}'; then
    role="deno"
  fi
  if ! is_expected_proc "$role" "$pid"; then
    echo "Skipping PID $pid (unexpected process for $role)."
    continue
  fi
  echo "Stopping $role PID $pid"
  kill "$pid" 2>/dev/null || true
  sleep 0.5
  if kill -0 "$pid" 2>/dev/null; then
    kill -9 "$pid" 2>/dev/null || true
  fi
<<<<<<< Updated upstream
done <<< "$all_pids"
=======
done <<< "$(printf '%s\n' "$flask_pids" | awk 'NF' | sort -u)"

if [ -n "$windows_pids" ]; then
  while IFS= read -r pid; do
    [ -z "$pid" ] && continue
    echo "Stopping Windows Flask PID $pid"
    cmd.exe /c taskkill /PID "$pid" /F >/dev/null 2>&1 || true
  done <<< "$(printf '%s\n' "$windows_pids" | awk 'NF' | sort -u)"
fi
>>>>>>> Stashed changes

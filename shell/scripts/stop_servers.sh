#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

FLASK_PORT="${FLASK_PORT:-5000}"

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
  local pid="$1"
  local cmd

  cmd="$(get_cmdline "$pid")"
  if [ -z "$cmd" ]; then
    return 1
  fi

  if [[ "$cmd" == *"run.py"* ]] && [[ "$cmd" == *"$REPO_ROOT"* ]]; then
    return 0
  fi

  return 1
}

flask_pids="$(get_pids_for_port "$FLASK_PORT")"

if [ -z "$flask_pids" ]; then
  echo "No Flask server running."
  exit 0
fi

while IFS= read -r pid; do
  [ -z "$pid" ] && continue
  if ! is_expected_proc "$pid"; then
    echo "Skipping PID $pid (unexpected process)."
    continue
  fi
  echo "Stopping Flask PID $pid"
  kill "$pid" 2>/dev/null || true
  sleep 0.5
  if kill -0 "$pid" 2>/dev/null; then
    kill -9 "$pid" 2>/dev/null || true
  fi
done <<< "$(printf '%s\n' "$flask_pids" | awk 'NF' | sort -u)"

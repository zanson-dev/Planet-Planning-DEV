#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

FLASK_PORT="${FLASK_PORT:-5000}"
DENO_PORT="${DENO_PORT:-8000}"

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

flask_pids="$(get_pids_for_port "$FLASK_PORT")"
deno_pids="$(get_pids_for_port "$DENO_PORT")"

is_running=0
if [ -n "$flask_pids$deno_pids" ]; then
  is_running=1
fi

if [ "$is_running" -eq 0 ]; then
  echo "No Flask/Deno servers running."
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
done <<< "$all_pids"

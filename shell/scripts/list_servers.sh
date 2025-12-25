#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

FLASK_PORT="${FLASK_PORT:-5000}"
DENO_PORT="${DENO_PORT:-8000}"

truncate() {
  local text="$1"
  local limit="${2:-200}"
  if [ ${#text} -le "$limit" ]; then
    printf '%s' "$text"
  else
    printf '%s...' "${text:0:$limit}"
  fi
}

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

list_connections() {
  local role="$1"
  shift
  local pids="$1"
  if [ -z "$pids" ]; then
    echo "$role: no listeners"
    return
  fi
  while IFS= read -r pid; do
    [ -z "$pid" ] && continue
    local cmd
    cmd="$(get_cmdline "$pid")"
    echo "$role: PID=$pid CMD=$(truncate "$cmd")"
  done <<< "$pids"
}

flask_pids="$(get_pids_for_port "$FLASK_PORT")"
deno_pids="$(get_pids_for_port "$DENO_PORT")"

is_running=0
if [ -n "$flask_pids$deno_pids" ]; then
  is_running=1
fi

echo "Repo: $REPO_ROOT"
echo "Flask port: $FLASK_PORT"
echo "Deno port: $DENO_PORT"
echo "is_running=$is_running"

list_connections "Flask" "$flask_pids"
list_connections "Deno" "$deno_pids"

matches="$(pgrep -af 'run.py|deno_server.ts' 2>/dev/null || true)"
if [ -n "$matches" ]; then
  echo "Matched processes:"
  printf '%s\n' "$matches"
fi

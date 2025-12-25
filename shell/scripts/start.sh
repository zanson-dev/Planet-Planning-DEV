#!/usr/bin/env bash

set -euo pipefail



SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

LOG_DIR="${LOG_DIR:-$REPO_ROOT/shell/logs}"
mkdir -p "$LOG_DIR"
LOG_FILE="${LOG_FILE:-$LOG_DIR/start-$(date +%Y%m%d-%H%M%S).log}"
exec > >(tee -a "$LOG_FILE") 2>&1

if [ "${CI_ONLY:-0}" = "1" ]; then
  echo "CI-only mode; skipping server start."
  exit 0
fi

VENV_DIR="${VENV_DIR:-$REPO_ROOT/.venv}"
VENV_PY="$VENV_DIR/bin/python"
if [ -x "$VENV_PY" ]; then
  PYTHON_BIN="$VENV_PY"
else
  PYTHON_BIN="${PYTHON_BIN:-python3}"
fi
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Python not found. Install Python or set PYTHON_BIN." >&2
  exit 1
fi

DENO_BIN="${DENO_BIN:-deno}"
if ! command -v "$DENO_BIN" >/dev/null 2>&1; then
  echo "Deno not found. Install Deno or set DENO_BIN." >&2
  exit 1
fi

FLASK_HOST="${FLASK_HOST:-127.0.0.1}"
FLASK_PORT="${FLASK_PORT:-5000}"
DENO_HOST="${DENO_HOST:-127.0.0.1}"
DENO_PORT="${DENO_PORT:-8000}"

# Get JSON files from .env before startup.
# shellcheck disable=SC1091
. "$REPO_ROOT/shell/scripts/commands.sh"

# Load LLM settings from env.yml if present and not already set in the shell.
ENV_YML="${ENV_YML:-$REPO_ROOT/shell/config/env.yml}"
if [ -f "$ENV_YML" ]; then
  while IFS=: read -r key value; do
    key="$(echo "$key" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    value="$(echo "$value" | sed 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; s/^\"//; s/\"$//')"
    if [ -n "$key" ] && [ -z "${!key-}" ] && [ -n "$value" ]; then
      export "$key=$value"
    fi
  done < <(grep -E '^[[:space:]]*LLM_[A-Z0-9_]+:' "$ENV_YML")
fi

# Load LLM settings from .env if present (supports LLM_* and PPP_LLM_*).
DOTENV_FILE="${DOTENV_FILE:-$REPO_ROOT/.env}"
if [ -f "$DOTENV_FILE" ]; then
  while IFS='=' read -r key value; do
    key="$(echo "$key" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    value="$(echo "$value" | sed 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; s/^\"//; s/\"$//')"
    if [ -n "$key" ] && [ -z "${!key-}" ] && [ -n "$value" ]; then
      export "$key=$value"
    fi
  done < <(grep -E '^[[:space:]]*(PPP_)?LLM_[A-Z0-9_]+[[:space:]]*=' "$DOTENV_FILE")
fi

# Map PPP_LLM_* to LLM_* if LLM_* is not already set.
if [ -z "${LLM_ENDPOINT-}" ] && [ -n "${PPP_LLM_ENDPOINT-}" ]; then
  export LLM_ENDPOINT="$PPP_LLM_ENDPOINT"
fi
if [ -z "${LLM_MODEL-}" ] && [ -n "${PPP_LLM_MODEL-}" ]; then
  export LLM_MODEL="$PPP_LLM_MODEL"
fi
if [ -z "${LLM_FORMAT-}" ] && [ -n "${PPP_LLM_FORMAT-}" ]; then
  export LLM_FORMAT="$PPP_LLM_FORMAT"
fi
if [ -z "${LLM_TIMEOUT_SEC-}" ] && [ -n "${PPP_LLM_TIMEOUT_SEC-}" ]; then
  export LLM_TIMEOUT_SEC="$PPP_LLM_TIMEOUT_SEC"
fi



if ! "$PYTHON_BIN" -c "import bcrypt" >/dev/null 2>&1; then
  echo "bcrypt missing; installing..."
  "$PYTHON_BIN" -m pip install bcrypt
  if ! "$PYTHON_BIN" -c "import bcrypt" >/dev/null 2>&1; then
    echo "bcrypt install failed; retrying..." >&2
    "$PYTHON_BIN" -m pip install bcrypt
  else
    echo "bcrypt installed successfully."
  fi
fi





cleanup() {
  echo "Shutting down Flask PID $FLASK_PID"
  if kill -0 "$FLASK_PID" >/dev/null 2>&1; then
    kill "$FLASK_PID"
  fi
}
trap cleanup EXIT

SERVER_GATE="$FLASK_PORT" SERVER_PATH="$FLASK_HOST" "$PYTHON_BIN" run.py &
FLASK_PID=$!

SERVER_GATE="$DENO_PORT" SERVER_PATH="$DENO_HOST" FLASK_HOST="$FLASK_HOST" FLASK_PORT="$FLASK_PORT" \
  "$DENO_BIN" run --allow-net --allow-read --allow-env app/deno_server.ts

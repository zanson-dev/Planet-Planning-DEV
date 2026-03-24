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

FLASK_HOST="${FLASK_HOST:-127.0.0.1}"
FLASK_PORT="${FLASK_PORT:-5000}"
APP_DEBUG="${APP_DEBUG:-${DEBUG:-${IS_DEBUG:-0}}}"

# Load env-derived values and JSON path aliases.
# shellcheck disable=SC1091
. "$REPO_ROOT/shell/scripts/commands.sh"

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

echo "Starting Flask on http://$FLASK_HOST:$FLASK_PORT"
exec env APP_DEBUG="$APP_DEBUG" SERVER_GATE="$FLASK_PORT" SERVER_PATH="$FLASK_HOST" "$PYTHON_BIN" run.py

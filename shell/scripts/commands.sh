#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
DOTENV_FILE="${DOTENV_FILE:-$REPO_ROOT/.env}"
DOTENV_ALLOWED_KEYS_REGEX='^(APP_DEBUG|DEBUG|SECRET_KEY|ALLOW_UNSAFE_WERKZEUG|SERVER_GATE|SERVER_PATH|FEATURE_PROFILE|FEATURE_[A-Z0-9_]+|ENABLE_[A-Z0-9_]+|LOGGING_ENABLED|LOGGING_MODE|LOG_RETENTION_DAYS|LOG_ASYNC|UI_EVENT_LOGGING_ENABLED|PROJECT_ACCOUNT_AUTO_CREATE|PROJECT_ACCOUNT_START_AT|INVOICE_[A-Z0-9_]+|LLM_[A-Z0-9_]+|PPP_LLM_[A-Z0-9_]+|PYTHON_BIN|CI_ONLY|VENV_SKIP_INSTALL|FLASK_HOST|FLASK_PORT)$'


trim() {
  local s="$1"
  s="${s#"${s%%[![:space:]]*}"}"
  s="${s%"${s##*[![:space:]]}"}"
  printf '%s' "$s"
}

to_env_key() {
  local base="$1"
  base="${base%.*}"
  base="${base//[^A-Za-z0-9]/_}"
  base="$(printf '%s' "$base" | tr '[:lower:]' '[:upper:]')"
  printf '%s_JSON' "$base"
}

to_abs_path() {
  local val="$1"
  case "$val" in
    /*) printf '%s' "$val" ;;
    [A-Za-z]:\\*) printf '%s' "$val" ;;
    *) printf '%s/%s' "$REPO_ROOT" "$val" ;;
  esac
}

if [ -f "$DOTENV_FILE" ]; then
  while IFS= read -r line; do
    line="${line%%#*}"
    line="$(trim "$line")"
    [ -z "$line" ] && continue
    case "$line" in
      *=*)
        key="$(trim "${line%%=*}")"
        value="$(trim "${line#*=}")"
        value="${value%\"}"
        value="${value#\"}"
        ;;
      *)
        continue
        ;;
    esac

    if [[ "$key" =~ $DOTENV_ALLOWED_KEYS_REGEX ]] && [ -z "${!key-}" ]; then
      export "${key}=${value}"
      echo "export ${key}=${value}"
      if [ "$key" = "DEBUG" ] && [ -z "${APP_DEBUG-}" ]; then
        export "APP_DEBUG=${value}"
        echo "export APP_DEBUG=${value}"
      fi
    fi

    if [[ "$value" == *.json ]]; then
      derived="$(to_env_key "$(basename "$value")")"
      abs="$(to_abs_path "$value")"
      if [ -z "${!derived-}" ]; then
        export "${derived}=${abs}"
        echo "export ${derived}=${abs}"
      fi
    fi
  done < "$DOTENV_FILE"
fi

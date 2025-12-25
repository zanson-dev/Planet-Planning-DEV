#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
DOTENV_FILE="${DOTENV_FILE:-$REPO_ROOT/.env}"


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

    if [[ "$value" == *.json ]]; then
      derived="$(to_env_key "$(basename "$value")")"
      abs="$(to_abs_path "$value")"
      export "${derived}=${abs}"
      echo "export ${derived}=${abs}"
    fi
  done < "$DOTENV_FILE"
fi

#!/usr/bin/env bash
set -euo pipefail


BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$BASE_DIR/../.." && pwd)"

ENV_FILE="${ENV_FILE:-$REPO_ROOT/shell/config/env.yml}"
if [ -f "$ENV_FILE" ]; then
  set -a
  # shellcheck disable=SC1090
  . "$ENV_FILE"
  set +a
fi

      DENO_BIN="${DENO_BIN:-deno}"
      if ! command -v "$DENO_BIN" >/dev/null 2>&1; then
        if [ "$DENO_BIN" != "deno" ]; then
          echo "DENO_BIN is set to '$DENO_BIN' but not found." >&2
          exit 1
        fi
        echo "Deno not found; installing..."
        if ! command -v unzip >/dev/null 2>&1 && ! command -v 7z >/dev/null 2>&1; then
          if command -v apt-get >/dev/null 2>&1; then
            echo "Installing unzip (required by Deno installer)..."
            sudo apt-get update
            sudo apt-get install -y unzip
            sudo snap install deno
          else
            echo "Missing unzip/7z and no apt-get available to install it." >&2
            exit 1
          fi
        fi
        if command -v curl >/dev/null 2>&1; then
          curl -fsSL https://deno.land/install.sh | sh
        elif command -v wget >/dev/null 2>&1; then
          wget -qO- https://deno.land/install.sh | sh
        else
          echo "Neither curl nor wget is available to install Deno." >&2
          exit 1
        fi
      fi
      export DENO_INSTALL="${DENO_INSTALL:-$HOME/.deno}"
      export PATH="$DENO_INSTALL/bin:$PATH"
      if ! command -v deno >/dev/null 2>&1; then
        echo "Deno still not found after install." >&2
        exit 1
      fi
      if ! grep -qs 'DENO_INSTALL' "$HOME/.bashrc" 2>/dev/null; then
        {
          echo ''
          echo '# Added by Kalkyl installer for Deno'
          echo 'export DENO_INSTALL="$HOME/.deno"'
          echo 'export PATH="$DENO_INSTALL/bin:$PATH"'
        } >> "$HOME/.bashrc"
      fi

    TARGET_FOLDER="${TARGET_FOLDER:-}"
if [ -n "$TARGET_FOLDER" ]; then
    TARGET_DIR="${REPO_ROOT%/}/${TARGET_FOLDER#/}"

fi
      ci="$(dirname "${BASH_SOURCE[0]%/}"/" ci.yml" && pwd)"

      PY_BIN="/usr/bin/python3"


      gh workflow run "ci".yml "$SUDO_PASSWORD"

      VENV_DIR="${VENV_DIR:-.venv}"

      py="$(dirname "${BASH_SOURCE[0]%/}"/"${VENV_DIR#/}" && pwd)"




      req2="$(cd .."$(dirname "${BASH_SOURCE[0]%/}" && pwd)")"
      req1="$(cd .. "$(dirname "${BASH_SOURCE[0]%/}" && pwd)")"
      echo "$req2"
      req2="$(cd .. && pwd)"/$lol1
      req1="$(cd .. && pwd)"/$lol2


      echo cd "$lol1"="$(cd .. && pwd)"/$lol2

      echo PY_BIN="$lol2"="$(cd .. && pwd)""/"${VENV_PY}"3"

      echo "$PY_BIN"
      echo 'export PATH="~/home/sebgeson/%/:$PATH"'"" >> ~/"$PY_BIN"
      source ~/PY_BIN
 if [ "${VENV_SKIP_INSTALL:-0}" != "1" ]""; then
            "$PY_BIN" -m pip install -r requirements.txt
        echo "Dependencies installed..."

  else
      echo "Skipping dependency install (VENV_SKIP_INSTALL=0)."



  fi

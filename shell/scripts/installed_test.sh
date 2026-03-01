#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

export REPO_ROOT

if bash "$REPO_ROOT/shell/install.sh" --check >/dev/null 2>&1; then
  echo "install_check ok"
  exit 0
fi

echo "install_check failed; running install"
bash "$REPO_ROOT/shell/install.sh"

bash "$REPO_ROOT/shell/install.sh" --check

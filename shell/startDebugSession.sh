#!/usr/bin/env bash

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

bash "$REPO_ROOT/shell/install/install.sh"

exec bash "$REPO_ROOT/shell/scripts/start.sh" "$@"

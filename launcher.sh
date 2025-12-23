#!/usr/bin/env bash
set -euo pipefail

echo "Good morning master!"
echo "Let's get this party started!"

# Launch the Windows .exe on Windows shells; otherwise fall back to bash.
is_wsl=0
if [ -n "${WSL_INTEROP:-}" ] || grep -qi microsoft /proc/version 2>/dev/null; then
  is_wsl=1
fi

case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*)
    WIN_EXE="C:\\Users\\sebas\\Documents\\Code\\Kalkyl\\shell\\planetplanner.exe"
    cmd.exe /c "$WIN_EXE"
    ;;
  *)
    if [ "$is_wsl" = "1" ] && command -v cmd.exe >/dev/null 2>&1; then
      WIN_EXE="C:\\Users\\sebas\\Documents\\Code\\Kalkyl\\shell\\planetplanner.exe"
      set +e
      cmd.exe /c "$WIN_EXE"
      cmd_status=$?
      set -e
      if [ "$cmd_status" -ne 0 ]; then
        echo "Windows interop failed (cmd.exe exit $cmd_status); falling back to bash."
        bash /mnt/c/Users/sebas/Documents/Code/Kalkyl/shell/scripts/start.sh
      fi
    else
      bash /mnt/c/Users/sebas/Documents/Code/Kalkyl/shell/scripts/start.sh
    fi
    ;;
esac

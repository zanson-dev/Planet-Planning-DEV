from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_mobile_companion_check_passes() -> None:
    script = REPO_ROOT / "scripts" / "mobile_companion_check.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "[PASS] companion-root" in result.stdout
    assert "[PASS] companion-backend-contract" in result.stdout
    assert "[PASS] companion-mobile-contract" in result.stdout
    assert "[PASS] companion-backend-runtime" in result.stdout
    assert "[PASS] companion-backend-health" in result.stdout
    assert "Summary: 7/7 checks passed" in result.stdout

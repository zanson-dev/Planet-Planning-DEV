"""PPP file sandbox helpers."""

from __future__ import annotations

from pathlib import Path


PPP_BASE_DIR = Path(__file__).resolve().parent


class PPPSandboxError(ValueError):
    """Raised when PPP attempts to access a path outside its sandbox."""


def ppp_base_dir() -> Path:
    """Return the PPP sandbox root."""
    return PPP_BASE_DIR


def safe_source_path(path: Path) -> str:
    """Return a PPP-relative source path for diagnostics."""
    try:
        return str(path.resolve().relative_to(ppp_base_dir().resolve()))
    except Exception:
        return path.name


def resolve_ppp_path(*parts: str) -> Path:
    """Resolve a path inside the PPP sandbox."""
    return ensure_within_ppp(ppp_base_dir().joinpath(*parts))


def ensure_within_ppp(path: str | Path) -> Path:
    """Ensure a path stays within the PPP sandbox root."""
    raw_path = Path(path).expanduser()
    if not raw_path.is_absolute():
        raw_path = ppp_base_dir() / raw_path
    resolved = raw_path.resolve()
    base = ppp_base_dir().resolve()
    try:
        resolved.relative_to(base)
    except Exception as exc:
        raise PPPSandboxError(f"PPP file access blocked outside sandbox: {path}") from exc
    return resolved

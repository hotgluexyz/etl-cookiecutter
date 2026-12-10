"""Pick the newest `cookiecutter` executable on PATH and enforce version requirements."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

MIN_PYTHON = (3, 10)
MIN_COOKIECUTTER = (2, 3)


def _version(exe: str) -> tuple[int, int]:
    proc = subprocess.run(
        [exe, "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    text = (proc.stdout or "") + (proc.stderr or "")
    match = re.search(r"Cookiecutter\s+(\d+)\.(\d+)", text)
    if not match:
        return (0, 0)
    return int(match.group(1)), int(match.group(2))


def resolve_cookiecutter() -> tuple[str, tuple[int, int]]:
    seen: set[str] = set()
    candidates: list[str] = []

    def add(path: str | None) -> None:
        if not path:
            return
        p = Path(path).resolve()
        if p.is_file() and os.access(p, os.X_OK) and str(p) not in seen:
            seen.add(str(p))
            candidates.append(str(p))

    if shutil.which("zsh"):
        try:
            proc = subprocess.run(
                ["zsh", "-lc", "which -a cookiecutter 2>/dev/null || true"],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            proc = None
        if proc and proc.stdout:
            for line in proc.stdout.splitlines():
                add(line.strip())

    for part in os.environ.get("PATH", "").split(os.pathsep):
        add(os.path.join(part, "cookiecutter"))

    home = Path.home()
    add(str(home / ".pyenv" / "shims" / "cookiecutter"))
    add(str(home / ".local" / "bin" / "cookiecutter"))
    add(shutil.which("cookiecutter"))

    if not candidates:
        raise SystemExit(
            f"cookiecutter not found on PATH. Install Cookiecutter "
            f"{MIN_COOKIECUTTER[0]}.{MIN_COOKIECUTTER[1]}+ with Python "
            f"{MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ (pip install -U cookiecutter)."
        )

    best = max(candidates, key=lambda exe: _version(exe))
    return best, _version(best)


def ensure_supported_runtime() -> tuple[str, tuple[int, int]]:
    py = sys.version_info
    if (py.major, py.minor) < MIN_PYTHON:
        raise SystemExit(
            f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ is required; "
            f"this script is running on {py.major}.{py.minor}."
        )
    exe, cc_ver = resolve_cookiecutter()
    if cc_ver < MIN_COOKIECUTTER:
        raise SystemExit(
            f"Cookiecutter {MIN_COOKIECUTTER[0]}.{MIN_COOKIECUTTER[1]}+ is required; "
            f"found {cc_ver[0]}.{cc_ver[1]} at {exe}. "
            f"Upgrade with: pip install -U cookiecutter (Python "
            f"{MIN_PYTHON[0]}.{MIN_PYTHON[1]}+)."
        )
    return exe, cc_ver
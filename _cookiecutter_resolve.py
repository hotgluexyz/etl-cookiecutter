"""Pick the newest `cookiecutter` executable on PATH."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path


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

    proc = subprocess.run(
        ["zsh", "-lc", "which -a cookiecutter 2>/dev/null || true"],
        capture_output=True,
        text=True,
        check=False,
    )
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
            "cookiecutter not found on PATH. Install Cookiecutter ≥ 2.3 "
            "(e.g. pip install cookiecutter with Python 3.10+)."
        )

    best = max(candidates, key=lambda exe: _version(exe))
    return best, _version(best)
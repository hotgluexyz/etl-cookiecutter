#!/usr/bin/env python3
"""Validate _generated_samples layout per cookiecutter leaf option."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "_generated_samples"

ETL_STUBS = {
    "etl_basic.py",
    "etl_declarative.py",
    "etl_unified.py",
    "etl_bidirectional.py",
    "etl_widget.py",
}


def _fail(sample: str, msg: str) -> None:
    raise SystemExit(f"{sample}: {msg}")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def validate_dir(sample_dir: Path) -> None:
    name = sample_dir.name
    if not (sample_dir / "etl.py").is_file():
        _fail(name, "missing etl.py")

    for unwanted in ("tox.ini", "pyproject.toml"):
        if (sample_dir / unwanted).exists():
            _fail(name, f"must not include {unwanted}")

    for stub in ETL_STUBS:
        if (sample_dir / stub).exists():
            _fail(name, f"stale stub {stub} should not be shipped")

    extra_etl = [p.name for p in sample_dir.glob("etl*.py") if p.name != "etl.py"]
    if extra_etl:
        _fail(name, f"unexpected etl files: {extra_etl}")

    etl = _read(sample_dir / "etl.py")
    utils_path = sample_dir / "utils.py"
    has_utils = utils_path.is_file()
    utils = _read(utils_path) if has_utils else ""

    is_basic = name == "sample-basic"
    is_widget = "widget" in name
    is_bidir = name.startswith("sample-bidir")
    is_unified = "unified" in name

    if is_basic:
        if has_utils:
            _fail(name, "basic must not include utils.py")
        if (sample_dir / "streams").exists():
            _fail(name, "basic must not include streams/")
        return

    if not has_utils:
        _fail(name, "transformation sample missing utils.py")

    if is_widget:
        if "run_widget_streams" not in etl:
            _fail(name, "widget etl.py must call run_widget_streams")
        if "def run_widget_streams" not in utils:
            _fail(name, "widget utils.py must define run_widget_streams")
        for d in ("streams", "read_streams", "write_streams"):
            if (sample_dir / d).exists():
                _fail(name, f"widget must not include {d}/")
        return

    if "def run_widget_streams" in utils:
        _fail(name, "non-widget utils must not define run_widget_streams")

    if is_bidir:
        if (sample_dir / "streams").exists():
            _fail(name, "bidirectional must not include streams/")
        if not (sample_dir / "read_streams").is_dir():
            _fail(name, "bidirectional missing read_streams/")
        if not (sample_dir / "write_streams").is_dir():
            _fail(name, "bidirectional missing write_streams/")
    else:
        if not (sample_dir / "streams").is_dir():
            _fail(name, "one-way fixed/unified missing streams/")
        for d in ("read_streams", "write_streams"):
            if (sample_dir / d).exists():
                _fail(name, f"one-way must not include {d}/")

    if is_unified:
        if "validate_unified_records" not in utils:
            _fail(name, "unified sample missing validate_unified_records in utils.py")
        if any("TODO(agent)" in _read(p) for p in sample_dir.rglob("*.py")):
            _fail(name, "unified sample must use TODO: not TODO(agent):")
    elif "validate_unified_records" in utils:
        _fail(name, "fixed/widget utils must not include validate_unified_records")

    if re.search(r"\n{4,}", utils):
        _fail(name, "utils.py has excessive blank lines (4+ in a row)")

    req = sample_dir / "requirements.txt"
    if req.is_file():
        req_text = _read(req)
        if re.search(r"\n{3,}", req_text):
            _fail(name, "requirements.txt has excessive blank lines")
        if not req_text.endswith("\n") or req_text.endswith("\n\n"):
            _fail(name, "requirements.txt must end with a single trailing newline")
        if "unified" in name and "hotglue-models-" not in req_text:
            _fail(name, "unified sample missing hotglue-models in requirements.txt")
        if "unified" not in name and "hotglue-models-" in req_text:
            _fail(name, "non-unified requirements.txt must not pin hotglue-models")
        if "unified-accounting" in name and "@v2" not in req_text:
            _fail(name, "accounting sample must pin hotglue-models-accounting @v2")
        dev_tools = {"pytest", "ruff", "tox", "ty"}
        for line in req_text.splitlines():
            pkg = line.split("@")[0].split(">=")[0].split("==")[0].strip()
            if pkg in dev_tools:
                _fail(name, f"requirements.txt must not include dev tool: {pkg}")


def main() -> None:
    if not SAMPLES.is_dir():
        raise SystemExit(f"Missing {SAMPLES}")

    dirs = sorted(p for p in SAMPLES.iterdir() if p.is_dir())
    if len(dirs) != 11:
        raise SystemExit(f"Expected 11 samples, found {len(dirs)}")

    for d in dirs:
        validate_dir(d)

    print(f"OK: validated {len(dirs)} samples under {SAMPLES}")


if __name__ == "__main__":
    main()
"""Auto-test script to verify chore fixes.

This script performs non-functional checks (project hygiene) and writes a detailed log to logs/test_run.log.
Exits with 0 if all checks pass, non-zero otherwise.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).parent
LOG_PATH = ROOT / "logs" / "test_run.log"


def log_lines(lines: List[str]) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        for ln in lines:
            f.write(ln + "\n")


def check_file_removed(path: Path) -> Tuple[bool, str]:
    if not path.exists():
        return True, f"{path.name} not present"
    return False, f"{path.name} exists"


def check_requirements_empty(path: Path) -> Tuple[bool, str]:
    if not path.exists():
        return True, "requirements.txt not present (treated as empty)"
    with path.open("r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f]
    non_comment = [ln for ln in lines if ln and not ln.startswith("#")]
    if non_comment:
        return False, f"Found runtime deps: {non_comment}"
    return True, "No runtime dependencies listed"


def check_setup_metadata(path: Path) -> Tuple[bool, str]:
    if not path.exists():
        return False, "setup.py missing"
    text = path.read_text(encoding="utf-8")
    if "install_requires" not in text:
        return False, "install_requires not set in setup.py"
    if "python_requires" not in text:
        return False, "python_requires not set in setup.py"
    # Basic python_requires sanity check
    # look for >=3.9
    if ">=3.9" not in text:
        return False, "python_requires does not indicate >=3.9"
    return True, "setup.py contains install_requires and python_requires >=3.9"


def check_script_guard(path: Path) -> Tuple[bool, str]:
    if not path.exists():
        return False, f"{path} missing"
    text = path.read_text(encoding="utf-8")
    if "if __name__ == \"__main__\"" not in text:
        return False, "Missing __main__ guard"
    if "sys.path.append" in text:
        return False, "Contains sys.path manipulation"
    return True, "Script has __main__ guard and no sys.path hacks"


def check_run_sh(path: Path) -> Tuple[bool, str]:
    if not path.exists():
        return False, "run.sh missing"
    text = path.read_text(encoding="utf-8")
    if "python -m app.main" not in text:
        return False, "run.sh should use module invocation python -m app.main"
    return True, "run.sh uses module invocation"


def check_config_data_resolution() -> Tuple[bool, str]:
    try:
        # Importing config.config to reuse runtime resolution behavior
        import importlib

        cfg = importlib.import_module("config.config")
        data_file = getattr(cfg, "DATA_FILE", None)
        if not data_file:
            return False, "DATA_FILE not set in config module"
        p = Path(data_file)
        if not p.is_absolute():
            return False, f"DATA_FILE is not absolute: {data_file}"
        if not p.exists():
            return False, f"DATA_FILE does not exist: {data_file}"
        # Basic JSON validity check
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            return False, f"DATA_FILE is not valid JSON: {e}"
        return True, f"DATA_FILE resolved to absolute path and exists: {data_file}"
    except Exception as exc:  # pragma: no cover - defensive
        return False, f"Failed to import config: {exc}"


def check_gitignore_has_entries(path: Path, entries: List[str]) -> Tuple[bool, str]:
    if not path.exists():
        return False, ".gitignore missing"
    text = path.read_text(encoding="utf-8")
    missing = [e for e in entries if e not in text]
    if missing:
        return False, f"Missing entries in .gitignore: {missing}"
    return True, ".gitignore contains expected entries"


def run_all_checks() -> int:
    timestamp = datetime.now().isoformat()
    header = [f"=== AUTO TEST RUN: {timestamp} ==="]
    log_lines(header)

    checks = [
        ("temp_debug_removed", check_file_removed, (ROOT / "temp_debug.py",)),
        ("requirements_clean", check_requirements_empty, (ROOT / "requirements.txt",)),
        ("setup_metadata", check_setup_metadata, (ROOT / "setup.py",)),
        ("scripts_guard", check_script_guard, (ROOT / "scripts" / "run_local.py",)),
        ("run_sh_portable", check_run_sh, (ROOT / "scripts" / "run.sh",)),
        ("config_data_resolution", check_config_data_resolution, ()),
        ("gitignore_entries", check_gitignore_has_entries, (ROOT / ".gitignore", ["logs/", "__pycache__/"])),
    ]

    results = []
    all_ok = True
    for name, fn, args in checks:
        try:
            ok, msg = fn(*args)
        except Exception as e:  # pragma: no cover - defensive
            ok, msg = False, f"Exception during check: {e}"
        results.append((name, ok, msg))
        all_ok = all_ok and ok
        status = "PASS" if ok else "FAIL"
        log_lines([f"[{timestamp}] {name}: {status} - {msg}"])

    summary = "TEST PASSED" if all_ok else "TEST FAILED"
    log_lines([f"=== {summary} ===", ""])  # blank line to separate runs

    return 0 if all_ok else 2


if __name__ == "__main__":
    rc = run_all_checks()
    sys.exit(rc)

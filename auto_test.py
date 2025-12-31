"""
auto_test.py

Cross-platform verification script that checks the repository for the chore fixes described in `report.json`.
Writes a detailed run log to `logs/test_run.log` and exits with code 0 when all checks pass.
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"

checks = []


def write_log(lines):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def check_requirements_clean():
    """Ensure requirements.txt contains no unused runtime deps (requests, numpy)."""
    p = ROOT / "requirements.txt"
    if not p.exists():
        return False, "requirements.txt missing"
    lines = [l.strip() for l in p.read_text(encoding="utf-8").splitlines()]
    entries = [l for l in lines if l and not l.startswith("#")]
    if entries:
        return False, f"requirements.txt should be empty or only comments, found: {entries}"
    return True, "requirements.txt contains no runtime dependencies"


def check_setup_install_requires():
    p = ROOT / "setup.py"
    if not p.exists():
        return False, "setup.py missing"
    txt = p.read_text(encoding="utf-8")
    if "install_requires" not in txt:
        return False, "setup.py must declare install_requires"
    return True, "setup.py declares install_requires"


def check_run_local_guard():
    p = ROOT / "scripts" / "run_local.py"
    if not p.exists():
        return False, "scripts/run_local.py missing"
    txt = p.read_text(encoding="utf-8")
    if "if __name__ == \"__main__\":" in txt or "if __name__ == '__main__':" in txt:
        return True, "scripts/run_local.py has proper __main__ guard"
    # relax: check that main() is not invoked at import-level
    if "main()" in txt and "if __name__" not in txt:
        return False, "scripts/run_local.py calls main() at import time"
    return True, "scripts/run_local.py appears correct"


def check_run_sh_uses_module():
    p = ROOT / "scripts" / "run.sh"
    if not p.exists():
        return False, "scripts/run.sh missing"
    txt = p.read_text(encoding="utf-8")
    if "python -m app.main" in txt:
        return True, "scripts/run.sh uses module execution"
    return False, "scripts/run.sh should use 'python -m app.main'"


def check_temp_debug_deprecated():
    p = ROOT / "temp_debug.py"
    if not p.exists():
        return False, "temp_debug.py missing (expected deprecated stub)"
    txt = p.read_text(encoding="utf-8")
    if "DEPRECATED" in txt or "deprecated" in txt.lower():
        return True, "temp_debug.py marked as deprecated"
    return False, "temp_debug.py should be marked DEPRECATED or removed"


def check_data_file_exists():
    cfg = ROOT / "config" / "settings.json"
    if not cfg.exists():
        return False, "config/settings.json missing"
    try:
        j = json.loads(cfg.read_text(encoding="utf-8"))
    except Exception as e:
        return False, f"config/settings.json invalid JSON: {e}"
    data_file = j.get("data_file")
    if not data_file:
        return False, "config/settings.json does not contain 'data_file'"
    data_path = (ROOT / data_file).resolve()
    if not data_path.exists():
        return False, f"data file referenced in config not found: {data_file}"
    return True, f"data file exists: {data_file}"


def check_gitignore_contains_logs():
    p = ROOT / ".gitignore"
    if not p.exists():
        return False, ".gitignore missing"
    txt = p.read_text(encoding="utf-8")
    if "logs/" in txt:
        return True, ".gitignore contains logs/"
    return False, ".gitignore should contain 'logs/'"


def run_all_checks():
    available_checks = [
        check_requirements_clean,
        check_setup_install_requires,
        check_run_local_guard,
        check_run_sh_uses_module,
        check_temp_debug_deprecated,
        check_data_file_exists,
        check_gitignore_contains_logs,
    ]

    results = []
    all_pass = True
    header = f"auto_test run at {datetime.utcnow().isoformat()}Z"
    lines = ["=" * 72, header, "=" * 72]
    for chk in available_checks:
        name = chk.__name__
        ok, msg = chk()
        status = "PASS" if ok else "FAIL"
        lines.append(f"{status}: {name} - {msg}")
        results.append({"check": name, "ok": ok, "message": msg})
        if not ok:
            all_pass = False
    summary = "TEST PASSED" if all_pass else "TEST FAILED"
    lines.append("-")
    lines.append(f"Final result: {summary}")
    lines.append("=" * 72)
    write_log(lines)
    return all_pass, results


if __name__ == "__main__":
    ok, results = run_all_checks()
    # print summary to stdout for convenience
    for r in results:
        print(("PASS" if r["ok"] else "FAIL") + ": " + r["check"] + " - " + r["message"])
    print("\nLog written to:", LOG_FILE)
    sys.exit(0 if ok else 2)
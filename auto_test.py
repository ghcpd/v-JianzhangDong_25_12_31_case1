"""auto_test.py
Cross-platform verification script that checks the repository for the chore fixes
implemented in this change-set. Focuses on engineering/maintenance checks only — does
NOT execute or validate business logic.

Usage: python auto_test.py
Outputs: logs/test_run.log
Exit codes: 0 = all checks passed, non-zero = one or more checks failed
"""
from __future__ import annotations
import re
import sys
from pathlib import Path
from datetime import datetime
import json
import traceback

ROOT = Path(__file__).parent
LOG_PATH = ROOT / "logs" / "test_run.log"
REQS = ROOT / "requirements.txt"
SETTINGS = ROOT / "config" / "settings.json"
SETUP_PY = ROOT / "setup.py"
TEMP_DEBUG = ROOT / "temp_debug.py"
ARCHIVE_DEBUG = ROOT / "scripts" / "archived_temp_debug.py"
DATA_FILE_PATH = None


def write_log(lines: list[str]) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def timestamp() -> str:
    return datetime.utcnow().isoformat() + "Z"


def check_data_file_exists() -> tuple[bool, str]:
    try:
        if not SETTINGS.exists():
            return False, f"missing {SETTINGS}"
        cfg = json.loads(SETTINGS.read_text(encoding="utf-8"))
        df = cfg.get("data_file")
        if not df:
            return False, "settings.json does not define data_file"
        data_path = (SETTINGS.parent / df).resolve()
        global DATA_FILE_PATH
        DATA_FILE_PATH = data_path
        if not data_path.is_file():
            return False, f"configured data_file does not exist: {data_path}"
        # basic validation: must be valid JSON array
        txt = data_path.read_text(encoding="utf-8")
        parsed = json.loads(txt)
        if not isinstance(parsed, list):
            return False, "data file is not a JSON array"
        return True, f"data file exists and is valid JSON: {data_path}"
    except Exception as e:
        return False, f"exception while checking data file: {e}"


def list_py_files() -> list[Path]:
    skip = {".venv", "env", "build", "dist", "__pycache__"}
    files = []
    for p in ROOT.rglob("*.py"):
        if any(part in skip for part in p.parts):
            continue
        files.append(p)
    return files


def parse_requirements() -> list[str]:
    if not REQS.exists():
        return []
    pkgs = []
    for ln in REQS.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        # take the package name up to first [<>=]\s
        m = re.match(r"^([A-Za-z0-9_\-]+)", ln)
        if m:
            pkgs.append(m.group(1))
    return pkgs


def check_requirements_against_imports() -> tuple[bool, str]:
    pkgs = parse_requirements()
    if not pkgs:
        return True, "requirements.txt contains no runtime packages"
    py_files = list_py_files()
    missing = []
    for pkg in pkgs:
        pattern = re.compile(rf"(^|\n)\s*(from|import)\s+{re.escape(pkg)}\b")
        found = False
        for p in py_files:
            if pattern.search(p.read_text(encoding="utf-8")):
                found = True
                break
        if not found:
            missing.append(pkg)
    if missing:
        return False, f"packages listed but not imported: {', '.join(missing)}"
    return True, "requirements entries are referenced by imports"


def check_setup_sync() -> tuple[bool, str]:
    txt = SETUP_PY.read_text(encoding="utf-8")
    m = re.search(r"install_requires\s*=\s*\[([^\]]*)\]", txt, re.S)
    if not m:
        return False, "setup.py is missing an explicit install_requires=[] declaration"
    inside = m.group(1).strip()
    if not inside:
        install_requires = []
    else:
        install_requires = re.findall(r"['\"]([A-Za-z0-9_\-]+)['\"]", inside)
    reqs = parse_requirements()
    if set(install_requires) != set(reqs):
        return False, f"mismatch between setup.py.install_requires ({install_requires}) and requirements.txt ({reqs})"
    return True, "setup.py.install_requires matches requirements.txt"


def check_run_scripts() -> tuple[bool, str]:
    sh = (ROOT / "scripts" / "run.sh")
    ps = (ROOT / "scripts" / "run.ps1")
    if not sh.exists():
        return False, "missing scripts/run.sh"
    sh_txt = sh.read_text(encoding="utf-8")
    if "-m app.main" not in sh_txt and "app/main.py" not in sh_txt:
        return False, "scripts/run.sh does not run the package as a module"
    if not ps.exists():
        return False, "missing Windows launcher scripts/run.ps1"
    rl = (ROOT / "scripts" / "run_local.py")
    rl_txt = rl.read_text(encoding="utf-8")
    if "run_module(\"app.main\"" not in rl_txt and "runpy.run_module" not in rl_txt:
        return False, "scripts/run_local.py is not using a robust module-run approach"
    return True, "run scripts present and invoke app.main as a module"


def check_temp_debug_archived() -> tuple[bool, str]:
    if not TEMP_DEBUG.exists():
        return True, "temp_debug.py does not exist (ok)"
    txt = TEMP_DEBUG.read_text(encoding="utf-8")
    if "DEPRECATED" in txt and ARCHIVE_DEBUG.exists():
        return True, "temp_debug.py marked deprecated and archived"
    return False, "temp_debug.py should be removed or clearly archived (see scripts/archived_temp_debug.py)"


def check_gitignore_and_logs() -> tuple[bool, str]:
    gi = ROOT / ".gitignore"
    lg = ROOT / "logs"
    if not gi.exists():
        return False, ".gitignore is missing"
    if not lg.exists() or not lg.is_dir():
        return False, "logs/ directory is missing"
    # try writing a small file
    try:
        testf = lg / "auto_test_touch.tmp"
        testf.write_text("ok", encoding="utf-8")
        testf.unlink()
        return True, "logs/ present and writable"
    except Exception as e:
        return False, f"unable to write to logs/: {e}"


def run_all_checks() -> dict:
    checks = [
        ("data_file_exists", check_data_file_exists),
        ("requirements_vs_imports", check_requirements_against_imports),
        ("setup_sync", check_setup_sync),
        ("run_scripts", check_run_scripts),
        ("temp_debug_archived", check_temp_debug_archived),
        ("gitignore_and_logs", check_gitignore_and_logs),
    ]
    results = {}
    for name, fn in checks:
        try:
            ok, msg = fn()
        except Exception:
            ok = False
            msg = "exception: " + traceback.format_exc()
        results[name] = {"ok": bool(ok), "message": msg}
    return results


def pretty_and_exit(results: dict) -> None:
    lines = []
    lines.append(f"Auto-test run: {timestamp()}")
    lines.append("")
    failures = 0
    for k, v in results.items():
        status = "PASS" if v["ok"] else "FAIL"
        lines.append(f"[{status}] {k}: {v['message']}")
        if not v["ok"]:
            failures += 1
    lines.append("")
    if failures == 0:
        lines.append("TEST PASSED: all chore checks verified")
    else:
        lines.append(f"TEST FAILED: {failures} chore check(s) failed")
    write_log(lines)
    # print short summary to stdout as well
    for ln in lines:
        print(ln)
    sys.exit(0 if failures == 0 else 2)


if __name__ == "__main__":
    res = run_all_checks()
    pretty_and_exit(res)

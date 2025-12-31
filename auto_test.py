#!/usr/bin/env python3
"""
auto_test.py - Automated verification script for Chore issues resolution.

This script checks if all identified Chore issues have been resolved.
It verifies project structure, dependency declarations, configuration hygiene,
and absence of unused artifacts.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


def check_file_not_exists(file_path: str, description: str) -> bool:
    """Check that a file does not exist."""
    exists = Path(file_path).exists()
    status = "PASS" if not exists else "FAIL"
    print(f"{status}: {description} - {'File exists' if exists else 'File does not exist'}")
    return not exists


def check_file_exists(file_path: str, description: str) -> bool:
    """Check that a file exists."""
    exists = Path(file_path).exists()
    status = "PASS" if exists else "FAIL"
    print(f"{status}: {description} - {'File exists' if exists else 'File does not exist'}")
    return exists


def check_setup_py_dependencies() -> bool:
    """Check that setup.py has install_requires with expected dependencies."""
    setup_path = Path("setup.py")
    if not setup_path.exists():
        print("FAIL: setup.py does not exist")
        return False

    with setup_path.open("r", encoding="utf-8") as f:
        content = f.read()

    has_install_requires = "install_requires" in content
    has_requests = "requests" in content
    has_numpy = "numpy" in content

    if has_install_requires and has_requests and has_numpy:
        print("PASS: setup.py contains install_requires with requests and numpy")
        return True
    else:
        print("FAIL: setup.py missing proper install_requires")
        return False


def check_config_path() -> bool:
    """Check that settings.json has the corrected data_file path."""
    config_path = Path("config/settings.json")
    if not config_path.exists():
        print("FAIL: config/settings.json does not exist")
        return False

    with config_path.open("r", encoding="utf-8") as f:
        config = json.load(f)

    data_file = config.get("data_file")
    if data_file == "sample.json":
        print("PASS: settings.json has corrected data_file path")
        return True
    else:
        print(f"FAIL: settings.json data_file is '{data_file}', expected 'sample.json'")
        return False


def check_run_local_no_hack() -> bool:
    """Check that run_local.py does not contain sys.path hack."""
    run_path = Path("scripts/run_local.py")
    if not run_path.exists():
        print("FAIL: scripts/run_local.py does not exist")
        return False

    with run_path.open("r", encoding="utf-8") as f:
        content = f.read()

    has_sys_path = "sys.path.append" in content
    has_os_cwd = "os.getcwd()" in content

    if not has_sys_path and not has_os_cwd:
        print("PASS: run_local.py does not contain sys.path hack")
        return True
    else:
        print("FAIL: run_local.py still contains sys.path manipulation")
        return False


def main() -> int:
    """Run all verification checks and return exit code."""
    log_path = Path("logs/test_run.log")
    log_path.parent.mkdir(exist_ok=True)

    # Redirect stdout to log file
    original_stdout = sys.stdout
    with log_path.open("w", encoding="utf-8") as log_file:
        sys.stdout = log_file

        print(f"Chore Issues Verification - {datetime.now().isoformat()}")
        print("=" * 50)

        checks = [
            (lambda: check_file_not_exists("temp_debug.py", "Unused temp_debug.py file removed"), "Remove unused temp_debug.py"),
            (lambda: check_file_not_exists("requirements.txt", "Redundant requirements.txt removed"), "Unify dependencies in setup.py"),
            (lambda: check_file_not_exists("scripts/run.sh", "Platform-specific run.sh removed"), "Remove redundant run.sh"),
            (check_setup_py_dependencies, "Dependencies in setup.py"),
            (check_config_path, "Config path corrected"),
            (check_run_local_no_hack, "Remove sys.path hack in run_local.py"),
        ]

        all_passed = True
        for check_func, description in checks:
            try:
                result = check_func()
                all_passed = all_passed and result
            except Exception as e:
                print(f"ERROR: {description} - {e}")
                all_passed = False

        print("=" * 50)
        if all_passed:
            print("TEST PASSED: All Chore issues resolved")
        else:
            print("TEST FAILED: Some Chore issues remain")

        # Restore stdout
        sys.stdout = original_stdout

    # Print to console
    with log_path.open("r", encoding="utf-8") as f:
        print(f.read())

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
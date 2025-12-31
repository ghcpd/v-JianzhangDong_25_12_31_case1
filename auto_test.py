#!/usr/bin/env python3
"""
Automated verification script for Chore issues.

This script verifies that all identified Chore issues have been resolved.
It checks engineering maintenance concerns including:
  - Project structure and organization
  - Dependency declarations
  - Configuration handling
  - Unused artifacts
  - Cross-platform compatibility

The script is platform-independent and works on Windows, Linux, and macOS.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple


class ChoreVerifier:
    """Verifies that all identified Chore issues are resolved."""

    def __init__(self, project_root: Path):
        """Initialize the verifier with project root path."""
        self.project_root = project_root
        self.checks_passed: List[str] = []
        self.checks_failed: List[str] = []
        self.log_lines: List[str] = []

    def log(self, message: str) -> None:
        """Add a message to the log."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.log_lines.append(log_message)
        print(log_message)

    def write_log(self, log_file: Path) -> None:
        """Write accumulated logs to file."""
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, "w", encoding="utf-8") as f:
            f.write("\n".join(self.log_lines))
            f.write("\n")

    def verify_no_temp_files(self) -> bool:
        """Verify that temp_debug.py has been removed."""
        self.log("CHECK: Verifying removal of temporary debug files...")
        temp_debug_path = self.project_root / "temp_debug.py"
        
        if temp_debug_path.exists():
            self.log("  FAILED: temp_debug.py still exists")
            self.checks_failed.append("no_temp_files")
            return False
        
        self.log("  PASSED: temp_debug.py has been removed")
        self.checks_passed.append("no_temp_files")
        return True

    def verify_no_unix_scripts(self) -> bool:
        """Verify that run.sh (Unix-only script) has been removed."""
        self.log("CHECK: Verifying removal of Unix-only entry points...")
        run_sh_path = self.project_root / "scripts" / "run.sh"
        
        if run_sh_path.exists():
            self.log("  FAILED: scripts/run.sh still exists")
            self.checks_failed.append("no_unix_scripts")
            return False
        
        self.log("  PASSED: scripts/run.sh has been removed")
        self.checks_passed.append("no_unix_scripts")
        return True

    def verify_dependencies_in_requirements(self) -> bool:
        """Verify that all dependencies in requirements.txt have version constraints."""
        self.log("CHECK: Verifying version constraints in requirements.txt...")
        requirements_path = self.project_root / "requirements.txt"
        
        if not requirements_path.exists():
            self.log("  FAILED: requirements.txt not found")
            self.checks_failed.append("dependencies_in_requirements")
            return False
        
        with open(requirements_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        all_valid = True
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            
            # Check that line contains version specifier
            if not any(op in line for op in [">=", "<=", "==", "~=", "!="]):
                self.log(f"  FAILED: No version constraint for: {line}")
                all_valid = False
        
        if all_valid:
            self.log("  PASSED: All dependencies have version constraints")
            self.checks_passed.append("dependencies_in_requirements")
            return True
        else:
            self.checks_failed.append("dependencies_in_requirements")
            return False

    def verify_setup_py_dependencies(self) -> bool:
        """Verify that setup.py declares install_requires."""
        self.log("CHECK: Verifying dependency declaration in setup.py...")
        setup_path = self.project_root / "setup.py"
        
        if not setup_path.exists():
            self.log("  FAILED: setup.py not found")
            self.checks_failed.append("setup_py_dependencies")
            return False
        
        with open(setup_path, "r", encoding="utf-8") as f:
            setup_content = f.read()
        
        if "install_requires" not in setup_content:
            self.log("  FAILED: setup.py does not contain install_requires")
            self.checks_failed.append("setup_py_dependencies")
            return False
        
        if "requests" not in setup_content or "numpy" not in setup_content:
            self.log("  FAILED: setup.py install_requires missing required packages")
            self.checks_failed.append("setup_py_dependencies")
            return False
        
        self.log("  PASSED: setup.py properly declares dependencies")
        self.checks_passed.append("setup_py_dependencies")
        return True

    def verify_no_unused_imports(self) -> bool:
        """Verify that app/main.py doesn't have unused imports."""
        self.log("CHECK: Verifying no unused imports in app/main.py...")
        main_path = self.project_root / "app" / "main.py"
        
        if not main_path.exists():
            self.log("  FAILED: app/main.py not found")
            self.checks_failed.append("no_unused_imports")
            return False
        
        with open(main_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Check if 'import sys' exists (it shouldn't)
        if "import sys" in content:
            self.log("  FAILED: Unused 'import sys' found in app/main.py")
            self.checks_failed.append("no_unused_imports")
            return False
        
        self.log("  PASSED: app/main.py has no unused imports")
        self.checks_passed.append("no_unused_imports")
        return True

    def verify_clean_run_scripts(self) -> bool:
        """Verify that scripts/run_local.py is clean (no sys.path manipulation)."""
        self.log("CHECK: Verifying clean run scripts without sys.path manipulation...")
        run_local_path = self.project_root / "scripts" / "run_local.py"
        
        if not run_local_path.exists():
            self.log("  FAILED: scripts/run_local.py not found")
            self.checks_failed.append("clean_run_scripts")
            return False
        
        with open(run_local_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        if "sys.path" in content:
            self.log("  FAILED: sys.path manipulation found in scripts/run_local.py")
            self.checks_failed.append("clean_run_scripts")
            return False
        
        if "import os" in content or "import sys" in content and "sys.path" not in content:
            # Check if os/sys are used
            if "import os" in content and "os." not in content:
                self.log("  WARNING: Unused 'import os' in scripts/run_local.py")
            if "import sys" in content and "sys." not in content:
                self.log("  WARNING: Unused 'import sys' in scripts/run_local.py")
        
        self.log("  PASSED: scripts/run_local.py is clean")
        self.checks_passed.append("clean_run_scripts")
        return True

    def verify_config_path_handling(self) -> bool:
        """Verify that config.py handles paths properly."""
        self.log("CHECK: Verifying proper path handling in config.py...")
        config_path = self.project_root / "config" / "config.py"
        
        if not config_path.exists():
            self.log("  FAILED: config/config.py not found")
            self.checks_failed.append("config_path_handling")
            return False
        
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Check that path resolution is done using Path or environment-aware approach
        if "Path(" in content or "abspath" in content or "expanduser" in content:
            self.log("  PASSED: config/config.py uses proper path handling")
            self.checks_passed.append("config_path_handling")
            return True
        else:
            self.log("  FAILED: config/config.py doesn't use proper path handling")
            self.checks_failed.append("config_path_handling")
            return False

    def verify_gitignore_exists(self) -> bool:
        """Verify that .gitignore file exists."""
        self.log("CHECK: Verifying presence of .gitignore...")
        gitignore_path = self.project_root / ".gitignore"
        
        if not gitignore_path.exists():
            self.log("  FAILED: .gitignore not found")
            self.checks_failed.append("gitignore_exists")
            return False
        
        with open(gitignore_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Check for basic Python exclusions
        required_patterns = ["__pycache__", "*.pyc", "venv", ".venv"]
        found_patterns = sum(1 for pattern in required_patterns if pattern in content)
        
        if found_patterns < 2:
            self.log("  FAILED: .gitignore missing standard Python exclusions")
            self.checks_failed.append("gitignore_exists")
            return False
        
        self.log("  PASSED: .gitignore exists with proper Python exclusions")
        self.checks_passed.append("gitignore_exists")
        return True

    def verify_module_docstrings(self) -> bool:
        """Verify that app/__init__.py has a docstring."""
        self.log("CHECK: Verifying module docstrings in app/__init__.py...")
        init_path = self.project_root / "app" / "__init__.py"
        
        if not init_path.exists():
            self.log("  FAILED: app/__init__.py not found")
            self.checks_failed.append("module_docstrings")
            return False
        
        with open(init_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        
        # Check for docstring (triple quotes)
        if '"""' in content or "'''" in content:
            self.log("  PASSED: app/__init__.py has a module docstring")
            self.checks_passed.append("module_docstrings")
            return True
        else:
            self.log("  FAILED: app/__init__.py missing module docstring")
            self.checks_failed.append("module_docstrings")
            return False

    def verify_project_structure(self) -> bool:
        """Verify that project structure is clean and organized."""
        self.log("CHECK: Verifying project structure organization...")
        
        # Check required directories exist
        required_dirs = ["app", "config", "scripts", "logs"]
        all_exist = True
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.is_dir():
                self.log(f"  FAILED: Required directory '{dir_name}' not found")
                all_exist = False
        
        if not all_exist:
            self.checks_failed.append("project_structure")
            return False
        
        # Check for required files
        required_files = [
            "setup.py",
            "requirements.txt",
            ".gitignore",
            "app/main.py",
            "config/config.py",
            "scripts/run_local.py",
        ]
        
        for file_name in required_files:
            file_path = self.project_root / file_name
            if not file_path.is_file():
                self.log(f"  FAILED: Required file '{file_name}' not found")
                all_exist = False
        
        if all_exist:
            self.log("  PASSED: Project structure is well-organized")
            self.checks_passed.append("project_structure")
            return True
        else:
            self.checks_failed.append("project_structure")
            return False

    def run_all_checks(self) -> bool:
        """Run all verification checks."""
        self.log("=" * 70)
        self.log("CHORE ISSUES VERIFICATION SUITE")
        self.log("=" * 70)
        self.log("")
        
        # Run all checks
        results = [
            self.verify_no_temp_files(),
            self.verify_no_unix_scripts(),
            self.verify_dependencies_in_requirements(),
            self.verify_setup_py_dependencies(),
            self.verify_no_unused_imports(),
            self.verify_clean_run_scripts(),
            self.verify_config_path_handling(),
            self.verify_gitignore_exists(),
            self.verify_module_docstrings(),
            self.verify_project_structure(),
        ]
        
        # Summary
        self.log("")
        self.log("=" * 70)
        self.log("VERIFICATION SUMMARY")
        self.log("=" * 70)
        self.log(f"Total Checks Passed: {len(self.checks_passed)}")
        self.log(f"Total Checks Failed: {len(self.checks_failed)}")
        
        if self.checks_failed:
            self.log("")
            self.log("Failed Checks:")
            for check in self.checks_failed:
                self.log(f"  - {check}")
        
        # Final status
        self.log("")
        if all(results):
            self.log("TEST PASSED")
            self.log("All identified Chore issues have been resolved.")
            return True
        else:
            self.log("TEST FAILED")
            self.log("Some Chore issues remain unresolved.")
            return False


def main() -> int:
    """Main entry point."""
    # Determine project root
    project_root = Path(__file__).parent.resolve()
    
    # Create verifier
    verifier = ChoreVerifier(project_root)
    
    # Run all checks
    success = verifier.run_all_checks()
    
    # Write logs
    log_file = project_root / "logs" / "test_run.log"
    verifier.write_log(log_file)
    
    print(f"\nLogs written to: {log_file}")
    
    # Return appropriate exit code
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

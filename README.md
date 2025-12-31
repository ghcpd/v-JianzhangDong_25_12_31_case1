# Project maintenance & automated chore checks ✅

This repository received a set of non-functional (chore) cleanups and an automated verification tool to prevent regressions.

## What I changed (high-level)
- Added a sample data file: `data/sample.json` to satisfy `config/settings.json`.
- Cleaned `requirements.txt` (removed unused packages).
- Added minimal metadata and `install_requires` to `setup.py`.
- Made run scripts robust and cross-platform: `scripts/run.sh`, `scripts/run.ps1`, `scripts/run_local.py`.
- Archived an unused debug file: `scripts/archived_temp_debug.py` and marked `temp_debug.py` as deprecated.
- Added repo hygiene files: `.gitignore`, `logs/` (writable placeholder).
- Added an automated verifier: `auto_test.py` (writes `logs/test_run.log`).
- Produced a machine-readable chores report: `report.json`.

## Files added or modified (purpose)
- `auto_test.py` — cross-platform checks that verify all chore fixes (writes `logs/test_run.log`).
- `report.json` — structured list of identified chore issues and proposed fixes.
- `README.md` — this file.
- `data/sample.json` — minimal sample data referenced by `config/settings.json`.
- `scripts/run.ps1` — Windows launcher.
- `scripts/run.sh` — updated POSIX launcher (uses `python -m app.main`).
- `scripts/run_local.py` — more robust local runner.
- `scripts/archived_temp_debug.py` — archived original `temp_debug.py` content.
- `.gitignore` — common Python excludes.
- `logs/.gitkeep` — ensures `logs/` directory exists for runtime logs.
- `setup.py`, `requirements.txt` — cleaned and made consistent.

## How to set up (development machine)
Prereqs: Python 3.8+ (the project uses stdlib only).

1. Create and activate a virtual environment (recommended):
   - Windows (PowerShell): `python -m venv .venv; .\.venv\Scripts\Activate.ps1`
   - macOS / Linux: `python -m venv .venv; source .venv/bin/activate`
2. (Optional) Install dev dependencies if you add any.

Note: There are currently no runtime dependencies declared (standard-library only).

## How to run the app locally
- POSIX: `./scripts/run.sh`
- Windows: `.\scripts\run.ps1`
- Cross-platform (recommended): `python -m app.main`
- For quick local execution inside the repo: `python scripts/run_local.py`

## How to run the automated chore verifier
The verifier is platform-independent and performs only maintenance checks (it does NOT run business logic).

1. Run:
   `python auto_test.py`
2. Check the log at: `logs/test_run.log`
   - The file contains a timestamped record of each check and a final summary line.
   - Final summary shows `TEST PASSED` or `TEST FAILED`.

Exit codes:
- `0` — all chore checks passed
- non-zero — one or more chore checks failed (see `logs/test_run.log`)

## Interpreting `logs/test_run.log`
- Each check is listed with `PASS`/`FAIL` and a short explanation.
- The final line is either `TEST PASSED` or `TEST FAILED`.

## Notes & follow-ups (suggested, optional)
- Consider adding CI (GitHub Actions) to run `auto_test.py` on pushes and PRs.
- If the project gains third-party dependencies, keep `requirements.txt` and `setup.py` synchronized.

If you'd like, I can open a PR with these changes, add CI, or further tighten packaging (entry points, versioning).
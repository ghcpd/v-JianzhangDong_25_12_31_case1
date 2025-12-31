from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
# ensure repository root is on sys.path for local execution
sys.path.insert(0, str(ROOT))

if __name__ == "__main__":
    # execute the package module (equivalent to `python -m app.main`)
    runpy.run_module("app.main", run_name="__main__")

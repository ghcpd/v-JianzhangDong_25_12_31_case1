import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "settings.json"

with CONFIG_PATH.open("r", encoding="utf-8") as f:
    _config = json.load(f)

# Get data file path; resolve it relative to project root if it's relative
_data_file = _config["data_file"]
if _data_file.startswith("."):
    # Convert relative path to be relative to project root (parent of config directory)
    DATA_FILE = str(Path(__file__).parent.parent / _data_file)
else:
    DATA_FILE = _data_file

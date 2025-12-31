import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "settings.json"

with CONFIG_PATH.open("r", encoding="utf-8") as f:
    _config = json.load(f)

DATA_FILE = _config["data_file"]

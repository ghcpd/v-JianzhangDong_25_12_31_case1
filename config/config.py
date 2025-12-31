import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "settings.json"

with CONFIG_PATH.open("r", encoding="utf-8") as f:
    _config = json.load(f)

# Resolve data file path relative to the config directory to avoid depending on the
# current working directory when the application is executed from elsewhere.
DATA_FILE = str((Path(__file__).parent / _config["data_file"]).resolve())


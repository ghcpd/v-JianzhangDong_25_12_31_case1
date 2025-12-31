import json
from pathlib import Path

def load_data(file_path: str) -> list[dict]:
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

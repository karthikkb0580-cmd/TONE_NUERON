import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load_config():
    path = ROOT / "config" / "desktop.json"

    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)

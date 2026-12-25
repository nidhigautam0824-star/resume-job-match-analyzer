import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
TRACKER_FILE = DATA_DIR / "applications.json"

def load_tracker():
    DATA_DIR.mkdir(exist_ok=True)
    if not TRACKER_FILE.exists():
        return []
    try:
        return json.loads(TRACKER_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def save_tracker(items):
    DATA_DIR.mkdir(exist_ok=True)
    TRACKER_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")

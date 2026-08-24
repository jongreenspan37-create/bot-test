import json
import threading
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path("/var/log/app")
LOG_FILE = LOG_DIR / "events.log"

_lock = threading.Lock()


def log_event(event, **fields):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }
    line = json.dumps(entry)
    with _lock:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line + "\n")

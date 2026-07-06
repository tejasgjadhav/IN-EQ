"""JSON-file cache with TTL. Supabase can replace this behind the same interface."""
import hashlib
import json
import time
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parent.parent / ".cache"
CACHE_DIR.mkdir(exist_ok=True)


def get_or_fetch(key: str, ttl_seconds: int, fn):
    """Return cached value for key if fresh, else call fn(), store and return.
    None results are never cached, so transient fetch failures can retry."""
    path = CACHE_DIR / (hashlib.sha1(key.encode()).hexdigest() + ".json")
    if path.exists():
        try:
            blob = json.loads(path.read_text())
            if blob["expires"] > time.time() and blob["data"] is not None:
                return blob["data"]
        except (json.JSONDecodeError, KeyError):
            pass
    data = fn()
    if data is None:
        return None
    try:
        CACHE_DIR.mkdir(exist_ok=True)  # survives the dir being wiped at runtime
        path.write_text(json.dumps({"expires": time.time() + ttl_seconds, "data": data}))
    except TypeError:
        pass  # non-serializable results are simply not cached
    return data

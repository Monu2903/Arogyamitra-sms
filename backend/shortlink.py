"""Short link storage for tokens.

Stores short id -> token mapping in `data/token_links.json` and provides helpers
to create and retrieve links. IDs are URL-safe random strings.
"""
from pathlib import Path
import json
import secrets
import time
import logging
from typing import Optional, Dict

log = logging.getLogger(__name__)

DATA_FILE = Path(__file__).parent / "data" / "token_links.json"
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)


def _read() -> Dict[str, Dict]:
    try:
        if not DATA_FILE.exists():
            return {}
        return json.loads(DATA_FILE.read_text(encoding="utf-8") or "{}")
    except Exception:
        log.exception("Failed to read token links")
        return {}


def _write(d: Dict[str, Dict]) -> None:
    try:
        DATA_FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        log.exception("Failed to write token links")


def create_shortlink(token: str, profile: Optional[Dict] = None) -> str:
    d = _read()
    # try up to a few times to avoid collision
    for _ in range(5):
        sid = secrets.token_urlsafe(6)
        if sid not in d:
            d[sid] = {
                "token": token,
                "created_at": int(time.time()),
                "profile": profile or {}
            }
            _write(d)
            return sid
    # fallback to longer id
    sid = secrets.token_urlsafe(10)
    d[sid] = {"token": token, "created_at": int(time.time()), "profile": profile or {}}
    _write(d)
    return sid


def get_shortlink(sid: str) -> Optional[Dict]:
    d = _read()
    return d.get(sid)


def list_shortlinks() -> Dict[str, Dict]:
    return _read()

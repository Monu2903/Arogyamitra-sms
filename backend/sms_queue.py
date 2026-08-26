import json
import threading
import time
import logging
from pathlib import Path
from typing import Callable, Any

log = logging.getLogger(__name__)


class SMSQueue:
    """A simple file-backed outbound SMS queue with a background flusher.

    send_callback(item: dict) -> bool should attempt to send and return True on success.
    """

    def __init__(self, path: Path, send_callback: Callable[[dict], bool], max_attempts: int = 5):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.send_callback = send_callback
        self.max_attempts = max_attempts
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        if not self.path.exists():
            self._write([])

    # --- low-level file helpers
    def _read(self) -> list:
        try:
            return json.loads(self.path.read_text(encoding="utf-8") or "[]")
        except Exception:
            return []

    def _write(self, data: list) -> None:
        try:
            self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as exc:
            log.exception("Failed to write SMS queue: %s", exc)

    # --- public API
    def enqueue(self, to: str, body: str) -> None:
        item = {"to": to, "body": body, "attempts": 0, "last_attempt": None}
        with self._lock:
            q = self._read()
            q.append(item)
            self._write(q)
        log.info("Enqueued SMS to %s (queue size: %d)", to, len(q))

    def list(self) -> list:
        with self._lock:
            return self._read()

    def clear(self) -> None:
        with self._lock:
            self._write([])

    # --- flusher
    def _attempt_send(self, item: dict) -> bool:
        try:
            ok = bool(self.send_callback(item))
            return ok
        except Exception:
            log.exception("send_callback raised exception for %s", item.get("to"))
            return False

    def _flush_once(self) -> None:
        with self._lock:
            q = self._read()

        if not q:
            return

        changed = False
        remaining = []

        for item in q:
            if item.get("attempts", 0) >= self.max_attempts:
                log.warning("Dropping SMS to %s after %d attempts", item.get("to"), item.get("attempts", 0))
                changed = True
                continue

            success = self._attempt_send(item)
            item["attempts"] = item.get("attempts", 0) + 1
            item["last_attempt"] = int(time.time())

            if success:
                log.info("Flusher: sent SMS to %s after %d attempts", item.get("to"), item.get("attempts"))
                changed = True
                continue

            remaining.append(item)

        if changed:
            with self._lock:
                self._write(remaining)

    def _run(self, interval: int) -> None:
        log.info("SMSQueue flusher started (interval=%ds)", interval)
        while not self._stop.wait(interval):
            try:
                self._flush_once()
            except Exception:
                log.exception("Unexpected error in SMSQueue flusher")
        log.info("SMSQueue flusher stopped")

    def start(self, interval: int = 30) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, args=(interval,), daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)

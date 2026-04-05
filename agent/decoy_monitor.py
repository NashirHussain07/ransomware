from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import random
from threading import Lock

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer


class _DecoyEventHandler(FileSystemEventHandler):
    def __init__(self, sink: list[dict], sink_lock: Lock) -> None:
        self.sink = sink
        self.sink_lock = sink_lock

    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        path = Path(event.src_path)
        if not path.name.startswith("DEC0Y_"):
            return

        with self.sink_lock:
            self.sink.append(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "file": str(path),
                    "access_freq": random.uniform(0.3, 1.0),
                    "rename_burst": 1.0 if event.event_type == "moved" else random.uniform(0.0, 0.7),
                    "entropy_jump": random.uniform(0.2, 0.9),
                    "unknown_process_touch": random.choice([0.0, 1.0]),
                }
            )


class DecoyMonitor:
    def __init__(self, watch_dir: str) -> None:
        self.watch_dir = Path(watch_dir)
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        self._events: list[dict] = []
        self._lock = Lock()
        self._observer = Observer()

    def setup_decoys(self, count: int = 12) -> list[str]:
        created = []
        for i in range(count):
            fpath = self.watch_dir / f"DEC0Y_finance_{i:02d}.xlsx"
            if not fpath.exists():
                fpath.write_text("confidential: budget projections", encoding="utf-8")
            created.append(str(fpath))
        return created

    def start(self) -> None:
        handler = _DecoyEventHandler(self._events, self._lock)
        self._observer.schedule(handler, str(self.watch_dir), recursive=True)
        self._observer.start()

    def stop(self) -> None:
        self._observer.stop()
        self._observer.join(timeout=5)

    def drain_events(self) -> list[dict]:
        with self._lock:
            payload = list(self._events)
            self._events.clear()
        return payload

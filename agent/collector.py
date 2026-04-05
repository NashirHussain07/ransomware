from __future__ import annotations

from datetime import datetime, timezone
import random

import psutil


def collect_behavioral_events(max_events: int = 25) -> list[dict]:
    events: list[dict] = []
    for proc in psutil.process_iter(["name", "io_counters"]):
        if len(events) >= max_events:
            break
        try:
            io_stats = proc.info.get("io_counters")
            read_count = float(getattr(io_stats, "read_count", 0.0))
            write_count = float(getattr(io_stats, "write_count", 0.0))
            file_ops = min((read_count + write_count) / 1000.0, 1.0)

            events.append(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "process_name": proc.info.get("name") or "unknown",
                    "file_ops_per_min": file_ops,
                    "entropy_delta": random.uniform(0.0, 0.6),
                    "extension_change_rate": random.uniform(0.0, 0.6),
                    "failed_decrypt_ops": random.uniform(0.0, 0.4),
                    "shadow_copy_delete_attempt": random.choice([0.0, 0.0, 0.0, 1.0]),
                    "privilege_escalation_flag": random.choice([0.0, 0.0, 1.0]),
                }
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return events

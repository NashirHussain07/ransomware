from __future__ import annotations

import argparse
import socket
import time
from pathlib import Path

import requests
import yaml

from agent.collector import collect_behavioral_events
from agent.decoy_monitor import DecoyMonitor
from agent.sysmon_reader import read_sysmon_events


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="R-GUARD endpoint monitoring agent")
    parser.add_argument("--config", default="agent/config.example.yaml", help="Path to YAML config")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))

    server_url = cfg["server_url"].rstrip("/")
    agent_id = cfg["agent_id"]
    poll_seconds = int(cfg.get("poll_seconds", 10))
    sysmon_path = cfg.get("sysmon_xml_path", "")

    monitor = DecoyMonitor(cfg.get("decoy_watch_dir", "agent/decoy_files"))
    monitor.setup_decoys(count=int(cfg.get("decoy_count", 12)))
    monitor.start()

    host = socket.gethostname()
    ip_address = socket.gethostbyname(host)

    print(f"[R-GUARD Agent] Started as {agent_id} on {host}")

    try:
        while True:
            events = collect_behavioral_events(max_events=25)
            sysmon_events = read_sysmon_events(sysmon_path, limit=20)
            if sysmon_events:
                events.extend(sysmon_events)

            trap_events = monitor.drain_events()

            heartbeat_payload = {
                "agent_id": agent_id,
                "host": host,
                "ip_address": ip_address,
                "sysmon_enabled": bool(sysmon_path),
                "events": events,
                "trap_events": trap_events,
            }
            requests.post(f"{server_url}/agent/heartbeat", json=heartbeat_payload, timeout=20)

            detect_payload = {
                "agent_id": agent_id,
                "host": host,
                "events": events,
                "trap_events": trap_events,
            }
            resp = requests.post(f"{server_url}/agent/detect", json=detect_payload, timeout=30)
            verdict = resp.json()

            print(
                "[R-GUARD Agent] risk=",
                f"{verdict.get('risk_score', 0):.3f}",
                "behavior=",
                f"{verdict.get('behavioral_score', 0):.3f}",
                "decoy=",
                f"{verdict.get('decoy_score', 0):.3f}",
                "alert=",
                verdict.get("is_ransomware", False),
            )
            time.sleep(poll_seconds)
    finally:
        monitor.stop()


if __name__ == "__main__":
    main()

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET


def read_sysmon_events(sysmon_xml_path: str, limit: int = 50) -> list[dict]:
    if not sysmon_xml_path:
        return []

    path = Path(sysmon_xml_path)
    if not path.exists() or path.is_dir():
        return []

    try:
        root = ET.fromstring(path.read_text(encoding="utf-8"))
    except ET.ParseError:
        return []

    events: list[dict] = []
    for event in root.findall(".//Event")[:limit]:
        process_name = "unknown"
        event_data = event.find("EventData")
        if event_data is not None:
            for data in event_data.findall("Data"):
                if data.attrib.get("Name") == "Image":
                    process_name = (data.text or "unknown").split("\\")[-1]
                    break

        events.append(
            {
                "process_name": process_name,
                "file_ops_per_min": 0.4,
                "entropy_delta": 0.2,
                "extension_change_rate": 0.2,
                "failed_decrypt_ops": 0.0,
                "shadow_copy_delete_attempt": 0.0,
                "privilege_escalation_flag": 0.0,
            }
        )

    return events

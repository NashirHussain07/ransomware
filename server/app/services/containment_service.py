import psutil


class ContainmentService:
    def terminate_suspect_processes(self, process_names: list[str]) -> tuple[bool, str]:
        killed: list[str] = []
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                name = (proc.info.get("name") or "").lower()
                if name in [n.lower() for n in process_names if n]:
                    proc.terminate()
                    killed.append(f"{name}:{proc.info.get('pid')}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        if killed:
            return True, f"Terminated suspect process(es): {', '.join(killed)}"
        return False, "No target process terminated. Manual isolation recommended."

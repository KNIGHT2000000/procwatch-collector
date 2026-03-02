import os

def read_processes() -> list:
    processes = []

    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue

        pid = int(entry)
        proc = _read_single(pid)
        if proc:
            processes.append(proc)

    processes.sort(key=lambda p: p["rss_kb"], reverse=True)
    return processes


def _read_single(pid: int) -> dict | None:
    base = f"/proc/{pid}"

    try:
        # --- Name ---
        with open(f"{base}/comm") as f:
            name = f.read().strip()

        # --- Memory + Threads ---
        rss_kb  = 0
        threads = 0
        with open(f"{base}/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    rss_kb = int(line.split()[1])
                elif line.startswith("Threads:"):
                    threads = int(line.split()[1])

        # --- CPU jiffies ---
        cpu_jiffies = 0
        with open(f"{base}/stat") as f:
            stat = f.read()
        close_paren = stat.rfind(")")
        if close_paren != -1:
            fields = stat[close_paren + 2:].split()
            if len(fields) > 12:
                cpu_jiffies = int(fields[11]) + int(fields[12])

        # --- File descriptor count ---
        fd_count = 0
        fd_path = f"{base}/fd"
        if os.access(fd_path, os.R_OK):
            fd_count = len(os.listdir(fd_path))

        return {
            "pid":         pid,
            "name":        name,
            "rss_kb":      rss_kb,
            "threads":     threads,
            "fd_count":    fd_count,
            "cpu_jiffies": cpu_jiffies
        }

    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None

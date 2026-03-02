import time

# Store previous reading so we can compute a delta
_prev = None

def read_cpu_percent() -> dict:
    global _prev

    ticks = _parse_stat()
    now = time.time()

    if _prev is None:
        _prev = (ticks, now)
        return {"percent": 0.0, "cores": ticks["cores"]}

    prev_ticks, prev_time = _prev
    _prev = (ticks, now)

    # Delta between this read and last read
    delta_total = ticks["total"] - prev_ticks["total"]
    delta_busy  = ticks["busy"]  - prev_ticks["busy"]

    percent = 0.0 if delta_total == 0 else round(100.0 * delta_busy / delta_total, 2)

    return {
        "percent": percent,
        "cores": ticks["cores"]
    }


def _parse_stat() -> dict:
    total = 0
    busy  = 0
    cores = 0

    with open("/proc/stat") as f:
        for line in f:
            if not line.startswith("cpu"):
                break
            parts = line.split()
            if parts[0] == "cpu":
                # system-wide aggregate line
                # format: cpu user nice system idle iowait irq softirq
                values = list(map(int, parts[1:8]))
                user, nice, system, idle, iowait, irq, softirq = values
                total = sum(values)
                busy  = total - idle - iowait
            else:
                cores += 1  # cpu0, cpu1, etc.

    return {"total": total, "busy": busy, "cores": cores}

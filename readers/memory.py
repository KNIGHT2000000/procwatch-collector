def read_memory() -> dict:
    info = {}

    with open("/proc/meminfo") as f:
        for line in f:
            parts = line.split()
            # Format: "MemTotal:   16384000 kB"
            key = parts[0].rstrip(":")
            val = int(parts[1])  # always in kB
            info[key] = val

    mem_total  = info.get("MemTotal", 0)
    mem_avail  = info.get("MemAvailable", 0)
    mem_free   = info.get("MemFree", 0)
    buffers    = info.get("Buffers", 0)
    cached     = info.get("Cached", 0)
    swap_total = info.get("SwapTotal", 0)
    swap_free  = info.get("SwapFree", 0)

    mem_used = mem_total - mem_avail

    return {
        "total_kb":      mem_total,
        "used_kb":       mem_used,
        "free_kb":       mem_free,
        "available_kb":  mem_avail,
        "buffers_kb":    buffers,
        "cached_kb":     cached,
        "swap_total_kb": swap_total,
        "swap_used_kb":  swap_total - swap_free,
        "percent_used":  round(100.0 * mem_used / mem_total, 2) if mem_total else 0
    }

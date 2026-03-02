def read_connections() -> list:
    connections = []

    for path in ["/proc/net/tcp", "/proc/net/tcp6"]:
        try:
            with open(path) as f:
                lines = f.readlines()[1:]  # skip header
            for line in lines:
                conn = _parse_line(line.strip())
                if conn:
                    connections.append(conn)
        except FileNotFoundError:
            pass

    return connections


TCP_STATES = {
    "01": "ESTABLISHED", "02": "SYN_SENT",  "03": "SYN_RECV",
    "04": "FIN_WAIT1",   "05": "FIN_WAIT2", "06": "TIME_WAIT",
    "07": "CLOSE",       "08": "CLOSE_WAIT","09": "LAST_ACK",
    "0A": "LISTEN",      "0B": "CLOSING"
}


def _parse_line(line: str) -> dict | None:
    try:
        parts = line.split()
        local  = parts[1]
        remote = parts[2]
        state  = TCP_STATES.get(parts[3].upper(), parts[3])

        return {
            "local_address":  _hex_to_ip(local.split(":")[0]),
            "local_port":     int(local.split(":")[1], 16),
            "remote_address": _hex_to_ip(remote.split(":")[0]),
            "remote_port":    int(remote.split(":")[1], 16),
            "state":          state
        }
    except Exception:
        return None


def _hex_to_ip(hex_str: str) -> str:
    if len(hex_str) == 8:
        n = int(hex_str, 16)
        return f"{n & 0xFF}.{(n>>8) & 0xFF}.{(n>>16) & 0xFF}.{(n>>24) & 0xFF}"
    return hex_str  # IPv6 — return raw

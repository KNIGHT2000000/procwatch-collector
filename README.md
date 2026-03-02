# ProcWatch — Collector Service

> Linux kernel metrics from `/proc`, served as a REST API.

## What This Does

This service reads directly from Linux's `/proc` virtual filesystem —
the same data source that `htop`, `ps`, and `top` use — and exposes it
as a clean REST API. No shell commands, no `subprocess`, no `exec()`.
Pure Python file I/O against kernel-generated data.

## Why /proc?

`/proc` is a virtual filesystem maintained by the Linux kernel in memory.
When you read `/proc/stat`, the kernel generates that text on the fly from
live scheduler data. There is no disk involved. This means reads are
essentially free and always reflect the current system state.

## Architecture
```
Linux Kernel
├── /proc/stat          → CPU ticks (user, system, idle, iowait)
├── /proc/meminfo       → RAM, swap, buffers, cache
├── /proc/[pid]/status  → per-process memory + thread count
├── /proc/[pid]/stat    → per-process CPU jiffies
├── /proc/[pid]/fd/     → open file descriptor count
└── /proc/net/tcp       → TCP connections (hex-encoded IPs)
        │
        ▼
Python readers (pure file I/O)
        │
        ▼
FastAPI REST endpoints
        │
        ▼
Any HTTP client (Java dashboard, browser, curl)
```

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Service health check |
| GET | `/api/cpu` | System CPU % + core count |
| GET | `/api/memory` | RAM and swap breakdown |
| GET | `/api/processes` | All processes sorted by RSS |
| GET | `/api/processes/{pid}` | Single process by PID |
| GET | `/api/network` | Active TCP connections |
| GET | `/api/snapshot` | Everything in one call |

Interactive docs at `/docs` (Swagger UI, auto-generated).

## Setup
```bash
# Requires Python 3.12+ and pip
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn

# Run
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## What I Learned Building This

- Linux `/proc` filesystem structure and kernel data formats
- Why CPU % requires two snapshots and a delta (jiffies explained)
- Why `/proc/[pid]/stat` needs special parsing (comm field contains spaces)
- Little-endian hex IP encoding in `/proc/net/tcp`
- Python virtual environments and externally-managed Python environments
- FastAPI automatic schema generation and Swagger UI
- Microservice design — thin collector layer, logic in the consumer

## Part of ProcWatch

This is the collector half of a two-service system.
The Java dashboard client lives at:
→ [procwatch-client](https://github.com/KNIGHT2000000/procwatch-client-)

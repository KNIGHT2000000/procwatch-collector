from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from readers import cpu, memory, processes, network

app = FastAPI(
    title="ProcWatch Collector",
    description="Linux /proc data exposed as a REST API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/health")
def health():
    return {"status": "ok", "message": "ProcWatch collector is running"}


@app.get("/api/cpu")
def get_cpu():
    return cpu.read_cpu_percent()


@app.get("/api/memory")
def get_memory():
    return memory.read_memory()


@app.get("/api/processes")
def get_processes(limit: int = 50):
    procs = processes.read_processes()
    return {
        "count": len(procs),
        "processes": procs[:limit]
    }


@app.get("/api/processes/{pid}")
def get_process(pid: int):
    all_procs = processes.read_processes()
    match = next((p for p in all_procs if p["pid"] == pid), None)
    if not match:
        return {"error": f"PID {pid} not found"}
    return match


@app.get("/api/network")
def get_network():
    conns = network.read_connections()
    return {
        "count": len(conns),
        "connections": conns
    }


@app.get("/api/snapshot")
def get_full_snapshot():
    return {
        "cpu":       cpu.read_cpu_percent(),
        "memory":    memory.read_memory(),
        "processes": processes.read_processes()[:50],
        "network":   network.read_connections()
    }

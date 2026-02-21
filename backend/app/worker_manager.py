"""
worker_manager.py - Hardware-Aware Parallel Worker Manager

Automatically detects available RAM, CPU, and Ollama capacity
to launch the optimal number of parallel RQ workers.

Usage:
    python -m app.worker_manager            # Auto-detect and start workers
    python -m app.worker_manager --workers 4 # Force specific count
    python -m app.worker_manager --dry-run   # Show plan without starting
"""

import os
import sys
import time
import signal
import argparse
import subprocess
import multiprocessing
from pathlib import Path

import psutil
import requests

# ─────────────────────────────────────────────
# Hardware Constants (tuned for Ollama + llama2)
# ─────────────────────────────────────────────

# Ollama memory footprint per concurrent model request (GB)
# llama2 7B Q4 ≈ 4.5 GB | llama2 13B Q4 ≈ 8 GB | llama2 7B full ≈ 8 GB
OLLAMA_RAM_PER_WORKER_GB = 5.0

# RAM headroom to keep free for OS + ChromaDB + FastAPI (GB)
SYSTEM_RESERVE_RAM_GB = 4.0

# Minimum RAM needed to even start one worker (GB)
MIN_RAM_PER_WORKER_GB = 3.0

# CPU cores needed per worker (generation is CPU-bound on Apple Silicon)
CPU_CORES_PER_WORKER = 1

# Never go above this regardless of hardware (prevents Ollama OOM)
MAX_WORKERS_HARD_CAP = 8

# Always run at least this many if hardware allows
MIN_WORKERS = 1

# Ollama parallel env var (tells Ollama to accept N concurrent requests)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# ─────────────────────────────────────────────
# Hardware Detection
# ─────────────────────────────────────────────

def get_hardware_info() -> dict:
    """Detect available hardware resources."""
    mem = psutil.virtual_memory()
    cpu_count = psutil.cpu_count(logical=False) or psutil.cpu_count()  # prefer physical cores

    return {
        "total_ram_gb":     mem.total / (1024 ** 3),
        "available_ram_gb": mem.available / (1024 ** 3),
        "used_ram_gb":      mem.used / (1024 ** 3),
        "ram_percent":      mem.percent,
        "physical_cores":   psutil.cpu_count(logical=False) or 1,
        "logical_cores":    psutil.cpu_count(logical=True) or 1,
        "cpu_percent":      psutil.cpu_percent(interval=1),
    }


def get_ollama_status() -> dict:
    """Check Ollama health and loaded models."""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            models = r.json().get("models", [])
            return {
                "running": True,
                "models": [m["name"] for m in models],
                "model_count": len(models),
            }
    except Exception:
        pass
    return {"running": False, "models": [], "model_count": 0}


def calculate_optimal_workers(hw: dict, verbose: bool = True) -> int:
    """
    Calculate optimal worker count from hardware.

    Formula:
        workers = min(
            floor((available_ram - reserve) / ram_per_worker),
            floor(physical_cores / cores_per_worker),
            MAX_CAP
        )
    """
    available_ram = hw["available_ram_gb"]
    physical_cores = hw["physical_cores"]

    # RAM-based limit
    usable_ram = available_ram - SYSTEM_RESERVE_RAM_GB
    ram_workers = max(0, int(usable_ram / OLLAMA_RAM_PER_WORKER_GB))

    # CPU-based limit
    cpu_workers = max(1, int(physical_cores / CPU_CORES_PER_WORKER))

    # Take the bottleneck
    optimal = min(ram_workers, cpu_workers, MAX_WORKERS_HARD_CAP)
    optimal = max(optimal, MIN_WORKERS)

    if verbose:
        print("\n" + "═" * 58)
        print("  🖥️  Hardware Analysis")
        print("═" * 58)
        print(f"  Total RAM          : {hw['total_ram_gb']:.1f} GB")
        print(f"  Available RAM      : {available_ram:.1f} GB")
        print(f"  System Reserve     : {SYSTEM_RESERVE_RAM_GB:.1f} GB")
        print(f"  RAM per Worker     : {OLLAMA_RAM_PER_WORKER_GB:.1f} GB")
        print(f"  Physical Cores     : {physical_cores}")
        print(f"  ─────────────────────────────────────")
        print(f"  RAM-limited workers: {ram_workers}")
        print(f"  CPU-limited workers: {cpu_workers}")
        print(f"  ✅ Optimal workers  : {optimal}")
        print("═" * 58 + "\n")

    return optimal


# ─────────────────────────────────────────────
# Worker Process Management
# ─────────────────────────────────────────────

class WorkerProcess:
    """Manages a single RQ worker subprocess."""

    def __init__(self, worker_id: int):
        self.worker_id = worker_id
        self.process: subprocess.Popen | None = None
        self.started_at: float | None = None

    def start(self):
        env = os.environ.copy()
        # Critical for macOS — prevents fork safety errors
        env["OBJC_DISABLE_INITIALIZE_FORK_SAFETY"] = "YES"
        env["WORKER_ID"] = str(self.worker_id)

        cmd = [sys.executable, "-m", "app.worker"]

        print(f"  🚀 Starting Worker-{self.worker_id} (PID pending...)")
        self.process = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        self.started_at = time.time()
        print(f"  ✅ Worker-{self.worker_id} started (PID: {self.process.pid})")

    def is_alive(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def stop(self, timeout: int = 10):
        if self.process and self.is_alive():
            print(f"  🛑 Stopping Worker-{self.worker_id} (PID: {self.process.pid})")
            self.process.terminate()
            try:
                self.process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                print(f"  ⚠️  Worker-{self.worker_id} didn't stop gracefully, killing...")
                self.process.kill()

    def restart(self):
        print(f"  🔄 Restarting Worker-{self.worker_id}...")
        self.stop()
        time.sleep(1)
        self.start()


class ParallelWorkerManager:
    """
    Manages a pool of RQ worker processes.
    Monitors health and restarts crashed workers.
    """

    def __init__(self, num_workers: int):
        self.num_workers = num_workers
        self.workers: list[WorkerProcess] = []
        self._shutdown = False

        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)

    def _handle_shutdown(self, signum, frame):
        print("\n\n⚠️  Shutdown signal received. Stopping all workers...\n")
        self._shutdown = True

    def configure_ollama_parallelism(self):
        """
        Set OLLAMA_NUM_PARALLEL so Ollama can handle concurrent requests.
        Must be done BEFORE ollama serve is called (via env var).
        We print the instruction here since Ollama is already running.
        """
        print(f"\n💡 OLLAMA PARALLEL CONFIG (Important!)")
        print(f"   To allow Ollama to handle {self.num_workers} concurrent requests,")
        print(f"   restart Ollama with:")
        print(f"\n   OLLAMA_NUM_PARALLEL={self.num_workers} ollama serve")
        print(f"   OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_NUM_PARALLEL={self.num_workers} ollama serve\n")

    def start_all(self):
        """Start all worker processes."""
        print(f"\n🏭 Starting {self.num_workers} parallel worker(s)...\n")
        for i in range(1, self.num_workers + 1):
            w = WorkerProcess(worker_id=i)
            w.start()
            self.workers.append(w)
            time.sleep(0.5)  # Stagger starts to avoid Redis thundering herd
        print(f"\n✅ All {self.num_workers} workers started!\n")

    def stop_all(self):
        """Stop all worker processes."""
        print(f"\n🛑 Stopping {len(self.workers)} worker(s)...")
        for w in self.workers:
            w.stop()
        self.workers.clear()
        print("✅ All workers stopped.\n")

    def monitor(self, check_interval: int = 15):
        """
        Monitor loop — restarts crashed workers until shutdown.
        Runs in the foreground (blocking).
        """
        print(f"👀 Monitoring {self.num_workers} worker(s) "
              f"(checking every {check_interval}s). Ctrl+C to stop.\n")

        while not self._shutdown:
            for w in self.workers:
                if not w.is_alive():
                    print(f"  ⚠️  Worker-{w.worker_id} has died! Restarting...")
                    w.restart()

            # Print brief health summary
            alive = sum(1 for w in self.workers if w.is_alive())
            if alive < self.num_workers:
                print(f"  ⚠️  {alive}/{self.num_workers} workers alive")

            time.sleep(check_interval)

        self.stop_all()

    def run(self):
        """Start workers and begin monitoring."""
        self.configure_ollama_parallelism()
        self.start_all()
        self.monitor()


# ─────────────────────────────────────────────
# Tier Presets (for quick --preset flag)
# ─────────────────────────────────────────────

PRESETS = {
    "minimal":    1,   # 8 GB RAM  — 1 worker
    "standard":   2,   # 16 GB RAM — 2 workers
    "enhanced":   3,   # 24 GB RAM — 3 workers
    "high":       4,   # 32 GB RAM — 4 workers
    "ultra":      6,   # 48 GB RAM — 6 workers
    "enterprise": 8,   # 64 GB RAM — 8 workers
}


# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Hardware-aware parallel RQ worker manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m app.worker_manager                  # Auto-detect workers
  python -m app.worker_manager --workers 4      # Force 4 workers
  python -m app.worker_manager --preset high    # Use 'high' preset (4 workers)
  python -m app.worker_manager --dry-run        # Show plan, don't start
  python -m app.worker_manager --info           # Show hardware info only

Presets (RAM required → workers):
  minimal    8 GB  → 1 worker
  standard  16 GB  → 2 workers
  enhanced  24 GB  → 3 workers
  high      32 GB  → 4 workers
  ultra     48 GB  → 6 workers
  enterprise 64 GB → 8 workers
        """
    )
    parser.add_argument("--workers",  type=int, default=None,
                        help="Force a specific number of workers")
    parser.add_argument("--preset",   type=str, choices=PRESETS.keys(),
                        help="Use a named hardware preset")
    parser.add_argument("--dry-run",  action="store_true",
                        help="Show plan without starting workers")
    parser.add_argument("--info",     action="store_true",
                        help="Show hardware info and exit")
    parser.add_argument("--interval", type=int, default=15,
                        help="Health-check interval in seconds (default: 15)")

    args = parser.parse_args()

    print("\n" + "═" * 58)
    print("  🤖 QA Generator — Parallel Worker Manager")
    print("═" * 58)

    # Detect hardware
    hw = get_hardware_info()
    ollama = get_ollama_status()

    print(f"\n  📊 System: {hw['total_ram_gb']:.1f} GB RAM | "
          f"{hw['physical_cores']} cores | "
          f"RAM used: {hw['ram_percent']:.0f}%")
    print(f"  🦙 Ollama: {'✅ Running' if ollama['running'] else '❌ NOT running'} "
          f"| Models: {', '.join(ollama['models']) or 'none'}")

    if not ollama["running"]:
        print("\n  ⚠️  WARNING: Ollama is not running!")
        print("       Start it with: ollama serve")
        print("       Workers will still launch but jobs will fail.\n")

    if args.info:
        calculate_optimal_workers(hw, verbose=True)
        return

    # Determine worker count
    if args.workers:
        num_workers = max(1, min(args.workers, MAX_WORKERS_HARD_CAP))
        print(f"\n  📌 Using manually specified workers: {num_workers}")
    elif args.preset:
        num_workers = PRESETS[args.preset]
        print(f"\n  📌 Using preset '{args.preset}': {num_workers} workers")
    else:
        num_workers = calculate_optimal_workers(hw, verbose=True)

    if args.dry_run:
        print(f"\n  🔍 DRY RUN — Would start {num_workers} worker(s).")
        print(f"       Run without --dry-run to actually start them.\n")
        return

    # Start the worker pool
    manager = ParallelWorkerManager(num_workers=num_workers)
    manager.run()


if __name__ == "__main__":
    main()

"""
worker.py - RQ Worker Entry Point

A single worker process that picks up jobs from the Redis queue.
Run multiple instances of this for parallel job execution.

Run via worker_manager.py (recommended) or directly:
    python -m app.worker                         # Single worker
    python -m app.worker_manager --workers 4     # 4 parallel workers
    ./start_workers.sh                           # Auto-detect count
"""

import os
import sys
import logging

import redis
from rq import Worker, Queue, Connection

# ─── Config ──────────────────────────────────────────────────────────────────

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB   = int(os.getenv("REDIS_DB", 0))

# Worker identity (set by worker_manager.py)
WORKER_ID  = os.getenv("WORKER_ID", "1")

# Which queues to listen on (in priority order)
LISTEN_QUEUES = ["high", "default", "low"]

# ─── Logging ─────────────────────────────────────────────────────────────────

log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format=f"[Worker-{WORKER_ID}] %(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(f"{log_dir}/worker_{WORKER_ID}.log"),
    ]
)
logger = logging.getLogger(__name__)

# ─── macOS Fork Safety ────────────────────────────────────────────────────────

# This MUST be set before any forking happens (worker_manager sets it too)
os.environ.setdefault("OBJC_DISABLE_INITIALIZE_FORK_SAFETY", "YES")

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    logger.info(f"Starting Worker-{WORKER_ID}")
    logger.info(f"Connecting to Redis at {REDIS_HOST}:{REDIS_PORT}")

    conn = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=REDIS_DB,
    )

    # Verify Redis connection
    try:
        conn.ping()
        logger.info("✅ Redis connection OK")
    except redis.ConnectionError as e:
        logger.error(f"❌ Cannot connect to Redis: {e}")
        logger.error("   Make sure Redis is running: redis-server")
        sys.exit(1)

    queues = [Queue(name, connection=conn) for name in LISTEN_QUEUES]

    worker_name = f"worker-{WORKER_ID}"

    logger.info(f"👂 Listening on queues: {LISTEN_QUEUES}")
    logger.info(f"🏷️  Worker name: {worker_name}")

    with Connection(conn):
        worker = Worker(
            queues=queues,
            connection=conn,
            name=worker_name,
        )
        worker.work(
            with_scheduler=False,  # Scheduler runs separately if needed
            burst=False,           # Don't exit when queue is empty
        )


if __name__ == "__main__":
    main()

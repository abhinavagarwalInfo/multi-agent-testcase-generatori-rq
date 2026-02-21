# Parallel Worker Execution — Complete Guide

## 🔴 The Problem

Currently:
```
Job 1 → Worker → Processing (20 min) ← only this
Job 2 → Redis Queue → WAITING...
Job 3 → Redis Queue → WAITING...
```

With parallel workers:
```
Job 1 → Worker-1 → Processing simultaneously ✅
Job 2 → Worker-2 → Processing simultaneously ✅
Job 3 → Worker-3 → Processing simultaneously ✅
```

---

## 📐 Why One Worker = One Job at a Time

RQ (Python-RQ) workers are **single-process by default**. Each worker:
- Connects to Redis
- Picks up ONE job
- Runs it to completion
- Picks up the NEXT job

**Solution: Run multiple worker processes in parallel.**

---

## ⚡ Bottleneck Analysis

Two components limit parallelism:

### 1. RQ Workers (CPU / RAM)
Each worker runs the full agent pipeline. Needs:
- **~5 GB RAM** per worker (Ollama llama2 7B)
- **1 CPU core** per worker

### 2. Ollama (the real bottleneck)
By default, Ollama processes **one request at a time**.
Even with 4 workers, Ollama will queue their LLM requests.

**Fix**: Set `OLLAMA_NUM_PARALLEL` before starting Ollama.

---

## 🧮 Hardware → Worker Count Formula

```
workers = min(
    floor((available_ram_GB - 4) / 5),   ← RAM constraint
    physical_cpu_cores,                    ← CPU constraint
    8                                      ← Hard cap
)
```

### Quick Reference Table

| RAM    | Cores | Workers | Notes                        |
|--------|-------|---------|------------------------------|
| 8 GB   | 4     | **1**   | Minimum viable               |
| 16 GB  | 4     | **2**   | Standard laptop               |
| 16 GB  | 8     | **2**   | Still RAM-limited             |
| 24 GB  | 8     | **3**   | Good performance              |
| 32 GB  | 8     | **4**   | M1/M2 Pro sweet spot ✅       |
| 32 GB  | 12    | **4**   | Still RAM-limited             |
| 48 GB  | 12    | **6**   | M2 Max / Studio               |
| 64 GB  | 16    | **8**   | M2 Ultra / Enterprise         |
| 128 GB | 24    | **8**   | Capped at 8 (hard limit)      |

---

## 🚀 Quick Start

### Option A: Auto-detect (Recommended)

```bash
cd backend
./start_workers.sh
```

**Output example (32GB Mac):**
```
══════════════════════════════════════════════════
  🤖 QA Generator — Parallel Worker Manager
══════════════════════════════════════════════════

  System Hardware:
  Total RAM          : 32.0 GB
  Available RAM      : 24.3 GB
  System Reserve     : 4.0 GB
  RAM per Worker     : 5.0 GB (Ollama llama2)
  Physical Cores     : 8
  ─────────────────────────────────────
  RAM-limited workers: 4
  CPU-limited workers: 8
  ✅ Optimal workers  : 4

  ⚡ Ollama Parallel Configuration
  Restart Ollama with:

  OLLAMA_NUM_PARALLEL=4 ollama serve

  🚀 Launching 4 parallel worker(s)...
  ✅ Worker-1 started (PID: 12345)
  ✅ Worker-2 started (PID: 12346)
  ✅ Worker-3 started (PID: 12347)
  ✅ Worker-4 started (PID: 12348)

  ✅ All 4 workers started!
  👀 Monitoring workers (checking every 15s). Ctrl+C to stop.
```

---

### Option B: Force Specific Count

```bash
# Force 3 workers regardless of hardware
./start_workers.sh 3

# Or via Python:
python -m app.worker_manager --workers 3
```

---

### Option C: Use Presets

```bash
python -m app.worker_manager --preset standard   # 2 workers (16 GB)
python -m app.worker_manager --preset high       # 4 workers (32 GB)
python -m app.worker_manager --preset ultra      # 6 workers (48 GB)
```

---

### Option D: Manual Workers (Old Method — Still Works)

```bash
# Terminal 3:  Worker 1
cd backend && source venv/bin/activate
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker

# Terminal 6:  Worker 2
cd backend && source venv/bin/activate
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker

# Terminal 7:  Worker 3
cd backend && source venv/bin/activate
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
python -m app.worker
```

**Downside**: No auto-restart, no hardware detection, multiple terminals needed.

---

## 🦙 Critical: Configure Ollama for Parallel Requests

**This step is mandatory for real parallel processing!**

Without this, all workers compete for the same single Ollama thread.

### Stop Current Ollama

```bash
# Find Ollama process
pkill ollama
```

### Restart with Parallelism

```bash
# Replace N with your worker count
OLLAMA_NUM_PARALLEL=4 ollama serve

# Or with full configuration:
OLLAMA_NUM_PARALLEL=4 \
OLLAMA_MAX_LOADED_MODELS=1 \
OLLAMA_FLASH_ATTENTION=1 \
ollama serve
```

### Verify It's Working

```bash
# Should show parallel setting in response headers
curl http://localhost:11434/api/tags
```

### Add to Shell Profile (Permanent)

```bash
# Add to ~/.zshrc or ~/.bash_profile
echo 'export OLLAMA_NUM_PARALLEL=4' >> ~/.zshrc
source ~/.zshrc

# Then just:
ollama serve
```

---

## 📁 File Changes Required

### 1. Copy New Files to Backend

```bash
# From where you downloaded the files:

# Worker manager (new file)
cp worker_manager.py backend/app/worker_manager.py

# Updated worker.py (better logging, queue priority)
cp worker.py backend/app/worker.py

# Start script
cp start_workers.sh backend/start_workers.sh
chmod +x backend/start_workers.sh
```

### 2. Install psutil (if not already installed)

```bash
cd backend
source venv/bin/activate
pip install psutil
```

### 3. Verify Installation

```bash
cd backend
python -m app.worker_manager --dry-run
```

**Expected output:**
```
  🔍 DRY RUN — Would start 4 worker(s).
```

---

## 🔄 Complete Startup Procedure (New Flow)

### Terminal Layout

```
┌───────────────┬───────────────────────┬────────────────┐
│  Terminal 1   │      Terminal 2       │   Terminal 3   │
│    Ollama     │       Backend         │   Redis        │
│ (with N_PAR)  │  (uvicorn --host ...) │                │
├───────────────┴───────────────────────┴────────────────┤
│           Terminal 4: Frontend (npm start)              │
├────────────────────────────────────────────────────────┤
│           Terminal 5: ALL Workers (start_workers.sh)    │
│             (replaces old Terminal 3 single worker)     │
└────────────────────────────────────────────────────────┘
```

### Step-by-Step

**Terminal 1: Ollama (with parallelism)**
```bash
OLLAMA_NUM_PARALLEL=4 ollama serve
```

**Terminal 2: Backend**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 3: Redis**
```bash
redis-server
```

**Terminal 4: Frontend**
```bash
cd frontend
npm start
```

**Terminal 5: ALL Workers (NEW — replaces single worker)**
```bash
cd backend
./start_workers.sh
# or
./start_workers.sh 4   # force 4 workers
```

---

## 📊 Monitoring Workers

### Option 1: RQ Dashboard

```bash
pip install rq-dashboard
rq-dashboard
```

**Open:** http://localhost:9181

Shows:
- Active jobs per worker
- Queue depths
- Failed jobs
- Worker list

### Option 2: Redis CLI

```bash
# See all workers
redis-cli smembers rq:workers

# See queue depths
redis-cli llen rq:queue:default
redis-cli llen rq:queue:high
redis-cli llen rq:queue:low

# Watch in real-time
watch -n 2 'redis-cli llen rq:queue:default'
```

### Option 3: Worker Logs

```bash
# All workers combined
tail -f backend/logs/worker_*.log

# Specific worker
tail -f backend/logs/worker_2.log

# With color coding
tail -f backend/logs/worker_{1,2,3,4}.log
```

---

## ⚡ Performance Impact

### Before (1 worker)

```
User 1 submits → Processes (25 min) → Done
User 2 submits → Waits 25 min → Processes (25 min) → Done at 50 min
User 3 submits → Waits 50 min → Processes (25 min) → Done at 75 min
```

**Throughput**: ~2.4 jobs/hour

### After (4 workers)

```
User 1 → Worker-1 → Done at 25 min ✅
User 2 → Worker-2 → Done at 25 min ✅ (parallel!)
User 3 → Worker-3 → Done at 25 min ✅ (parallel!)
User 4 → Worker-4 → Done at 25 min ✅ (parallel!)
User 5 → Waits for slot → Done at 50 min
```

**Throughput**: ~9.6 jobs/hour (4× improvement)

---

## 🔧 Troubleshooting

### Workers Start But Jobs Still Slow

**Cause**: Ollama still single-threaded

**Fix**: Restart Ollama with `OLLAMA_NUM_PARALLEL=N`

```bash
pkill ollama
OLLAMA_NUM_PARALLEL=4 ollama serve
```

### "Cannot connect to Redis" Error

```bash
# Check Redis is running
redis-cli ping  # Should respond PONG

# If not, start it
redis-server
```

### Worker Crashes Immediately (macOS)

```bash
# Fix: Set environment variable
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# start_workers.sh and worker_manager.py set this automatically
```

### Out of Memory (OOM)

**Cause**: Too many workers for available RAM

**Fix**: Reduce workers
```bash
./start_workers.sh 2  # Force 2 workers
```

**Or check what's using RAM:**
```bash
# See per-process RAM
ps aux --sort=-%mem | head -10

# See Ollama RAM
ps aux | grep ollama
```

### Workers Not Picking Up Jobs

```bash
# Check queue has jobs
redis-cli llen rq:queue:default

# Check workers are registered
redis-cli smembers rq:workers

# Restart workers
# Ctrl+C in Terminal 5, then:
./start_workers.sh
```

---

## 🔍 Checking Hardware Info

```bash
# Show hardware analysis without starting workers
./start_workers.sh info

# Or
python -m app.worker_manager --info
```

**Example output:**
```
  🖥️  Hardware Analysis
══════════════════════════════════════════
  Total RAM          : 32.0 GB
  Available RAM      : 24.3 GB
  System Reserve     : 4.0 GB
  RAM per Worker     : 5.0 GB
  Physical Cores     : 8
  ─────────────────────────────────────
  RAM-limited workers: 4
  CPU-limited workers: 8
  ✅ Optimal workers  : 4
══════════════════════════════════════════
```

---

## 📋 Summary of All Commands

```bash
# Auto-detect and start optimal workers
./start_workers.sh

# Start specific number
./start_workers.sh 4

# Show hardware info without starting
./start_workers.sh info

# Python alternatives
python -m app.worker_manager                  # Auto
python -m app.worker_manager --workers 4      # Force 4
python -m app.worker_manager --preset high    # Preset
python -m app.worker_manager --dry-run        # Preview
python -m app.worker_manager --info           # Hardware info
```

---

## ✅ Success Indicators

After setup:

- [ ] `./start_workers.sh` launches N workers without errors
- [ ] Terminal shows `✅ Worker-N started (PID: ...)`
- [ ] RQ Dashboard (http://localhost:9181) shows N workers
- [ ] Submitting 3 jobs → all 3 start processing immediately (not queued)
- [ ] Each worker log file exists at `backend/logs/worker_N.log`
- [ ] Ollama restarted with `OLLAMA_NUM_PARALLEL=N`

---

**Result: Parallel processing scales with your hardware automatically!** 🚀

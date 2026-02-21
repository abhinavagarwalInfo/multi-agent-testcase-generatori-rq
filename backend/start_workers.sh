#!/bin/bash

###############################################################################
# start_workers.sh — Hardware-Aware Parallel Worker Launcher
#
# Usage:
#   ./start_workers.sh           # Auto-detect worker count
#   ./start_workers.sh 4         # Start exactly 4 workers
#   ./start_workers.sh auto      # Explicitly auto-detect
#   ./start_workers.sh info      # Show hardware info only
#
# This script:
#   1. Detects available RAM and CPU cores
#   2. Calculates optimal worker count
#   3. Configures Ollama for parallel requests
#   4. Launches workers with auto-restart via python worker_manager
###############################################################################

set -euo pipefail

# ─── Config ──────────────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR"
VENV_DIR="$BACKEND_DIR/venv"
LOG_DIR="$BACKEND_DIR/logs"
OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://localhost:11434}"

# RAM per worker in GB (Ollama llama2 7B uses ~5 GB)
RAM_PER_WORKER=5
# Reserve for OS + ChromaDB + FastAPI
SYSTEM_RESERVE=4
# Max workers (safety cap)
MAX_WORKERS=8

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

# ─── Functions ────────────────────────────────────────────────────────────────

header() {
    echo ""
    echo -e "${BOLD}══════════════════════════════════════════════════════════${NC}"
    echo -e "${BOLD}  🤖 QA Generator — Parallel Worker Manager${NC}"
    echo -e "${BOLD}══════════════════════════════════════════════════════════${NC}"
    echo ""
}

get_available_ram_gb() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS: get available memory
        local page_size vm_stat_out pages_free pages_inactive pages_speculative
        page_size=$(pagesize)
        vm_stat_out=$(vm_stat)
        pages_free=$(echo "$vm_stat_out" | awk '/Pages free/ {gsub(/\./, "", $3); print $3}')
        pages_inactive=$(echo "$vm_stat_out" | awk '/Pages inactive/ {gsub(/\./, "", $3); print $3}')
        pages_speculative=$(echo "$vm_stat_out" | awk '/Pages speculative/ {gsub(/\./, "", $3); print $3}')
        local avail_bytes=$(( (pages_free + pages_inactive + pages_speculative) * page_size ))
        echo $(( avail_bytes / 1024 / 1024 / 1024 ))
    else
        # Linux
        awk '/MemAvailable/ {print int($2/1024/1024)}' /proc/meminfo
    fi
}

get_total_ram_gb() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        system_profiler SPHardwareDataType 2>/dev/null | \
            awk '/Memory/ {print int($2)}' | head -1
    else
        awk '/MemTotal/ {print int($2/1024/1024)}' /proc/meminfo
    fi
}

get_physical_cores() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sysctl -n hw.physicalcpu 2>/dev/null || sysctl -n hw.ncpu
    else
        nproc --all
    fi
}

calculate_workers() {
    local available_ram total_ram cores
    available_ram=$(get_available_ram_gb)
    total_ram=$(get_total_ram_gb)
    cores=$(get_physical_cores)

    # RAM-based limit
    local usable_ram=$(( available_ram - SYSTEM_RESERVE ))
    local ram_workers=$(( usable_ram / RAM_PER_WORKER ))
    [[ $ram_workers -lt 1 ]] && ram_workers=1

    # CPU-based limit
    local cpu_workers=$cores

    # Take minimum of both constraints
    local optimal=$(( ram_workers < cpu_workers ? ram_workers : cpu_workers ))
    [[ $optimal -gt $MAX_WORKERS ]] && optimal=$MAX_WORKERS
    [[ $optimal -lt 1 ]] && optimal=1

    echo -e "${CYAN}  System Hardware:${NC}"
    echo -e "  Total RAM          : ${BOLD}${total_ram} GB${NC}"
    echo -e "  Available RAM      : ${available_ram} GB"
    echo -e "  System Reserve     : ${SYSTEM_RESERVE} GB"
    echo -e "  RAM per Worker     : ${RAM_PER_WORKER} GB (Ollama llama2)"
    echo -e "  Physical Cores     : ${cores}"
    echo -e "  ─────────────────────────────────────"
    echo -e "  RAM-limited workers: ${ram_workers}"
    echo -e "  CPU-limited workers: ${cpu_workers}"
    echo -e "  ${GREEN}✅ Optimal workers  : ${BOLD}${optimal}${NC}"
    echo ""

    echo "$optimal"
}

check_ollama() {
    if curl -sf "${OLLAMA_BASE_URL}/api/tags" > /dev/null 2>&1; then
        echo -e "  🦙 Ollama: ${GREEN}✅ Running${NC}"
        return 0
    else
        echo -e "  🦙 Ollama: ${RED}❌ Not running${NC}"
        echo -e "  ${YELLOW}⚠️  Start with: ollama serve${NC}"
        return 1
    fi
}

configure_ollama_parallel() {
    local n=$1
    echo ""
    echo -e "${YELLOW}  ⚡ Ollama Parallel Configuration${NC}"
    echo -e "  To process ${n} jobs simultaneously, restart Ollama with:"
    echo ""
    echo -e "${BOLD}  OLLAMA_NUM_PARALLEL=${n} ollama serve${NC}"
    echo ""
    echo -e "  ${CYAN}Or for full config:${NC}"
    echo -e "  OLLAMA_NUM_PARALLEL=${n} OLLAMA_MAX_LOADED_MODELS=1 ollama serve"
    echo ""
}

activate_venv() {
    if [[ -f "$VENV_DIR/bin/activate" ]]; then
        source "$VENV_DIR/bin/activate"
        echo -e "  ✅ Virtual environment activated"
    else
        echo -e "  ${YELLOW}⚠️  No venv found at $VENV_DIR${NC}"
        echo -e "  Using system Python: $(which python3)"
    fi
}

# ─── Main ────────────────────────────────────────────────────────────────────

header

# Parse args
MODE="${1:-auto}"

if [[ "$MODE" == "info" ]]; then
    echo -e "${CYAN}Hardware Information:${NC}"
    calculate_workers > /dev/null  # Print info, discard numeric result
    check_ollama || true
    exit 0
fi

# Determine worker count
if [[ "$MODE" =~ ^[0-9]+$ ]]; then
    NUM_WORKERS=$MODE
    echo -e "  📌 Using specified worker count: ${BOLD}${NUM_WORKERS}${NC}"
else
    echo -e "${CYAN}  Auto-detecting optimal worker count...${NC}"
    echo ""
    NUM_WORKERS=$(calculate_workers | tail -1)  # Last line = the number
fi

# Check Ollama
check_ollama || true
echo ""

# Show Ollama config instructions
configure_ollama_parallel "$NUM_WORKERS"

# Activate venv
echo -e "${CYAN}  Environment:${NC}"
cd "$BACKEND_DIR"
activate_venv

# Set macOS fork safety fix
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# Create log directory
mkdir -p "$LOG_DIR"

echo ""
echo -e "${GREEN}  🚀 Launching ${BOLD}${NUM_WORKERS}${NC}${GREEN} parallel worker(s)...${NC}"
echo -e "  Logs: $LOG_DIR/worker_N.log"
echo -e "  Press Ctrl+C to stop all workers"
echo ""

# ─── Use Python worker_manager for monitoring + restart ──────────────────────
# This is the recommended approach — it handles crash detection and restarts

exec python -m app.worker_manager --workers "$NUM_WORKERS"

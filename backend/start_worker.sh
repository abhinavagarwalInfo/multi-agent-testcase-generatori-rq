#!/bin/bash

################################################################################
# RQ Worker Startup Script - macOS Compatible
# 
# This script starts the Redis Queue worker for processing test case generation
# Includes fix for macOS fork() issues with Objective-C runtime
#
# Usage:
#   ./start_worker.sh
################################################################################

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "❌ Error: Virtual environment not found at venv/bin/activate"
    echo "Please run: python -m venv venv && pip install -r requirements.txt"
    exit 1
fi

# Fix for macOS fork() safety issue
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# Detect operating system and use appropriate worker
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS detected - use SimpleWorker (no fork)
    echo "🍎 macOS detected - using SimpleWorker (thread-based, no fork)"
    echo "📊 Starting RQ worker for queue: testcase-generation"
    echo "⏰ Worker will process jobs with 30-minute timeout"
    echo ""
    
    rq worker testcase-generation \
        --worker-class rq.worker.SimpleWorker \
        --with-scheduler \
        --name "macos-worker-$(hostname)-$$"
else
    # Linux/Unix - use standard worker (fork-based)
    echo "🐧 Linux/Unix detected - using standard worker (fork-based)"
    echo "📊 Starting RQ worker for queue: testcase-generation"
    echo "⏰ Worker will process jobs with 30-minute timeout"
    echo ""
    
    rq worker testcase-generation \
        --with-scheduler \
        --name "worker-$(hostname)-$$"
fi
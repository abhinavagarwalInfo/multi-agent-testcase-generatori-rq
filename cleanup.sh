#!/bin/bash

##############################################################################
# QA Test Case Generator - Cleanup Script (Unix/Mac/Linux)
# 
# This script cleans up:
# - Backend data (uploads, exports, ChromaDB)
# - Backend logs
# - Python virtual environment
# - Python cache files
# - Node modules (optional)
#
# Usage:
#   chmod +x cleanup.sh
#   ./cleanup.sh [--all]
#
# Options:
#   --all    Also remove node_modules and reinstall dependencies
##############################################################################

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   QA Test Case Generator - Cleanup Script     ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Function to print status
print_status() {
    echo -e "${YELLOW}➜${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Function to get directory size
get_dir_size() {
    if [ -d "$1" ]; then
        du -sh "$1" 2>/dev/null | cut -f1
    else
        echo "0B"
    fi
}

# Calculate total size before cleanup
print_status "Calculating current storage usage..."
echo ""

UPLOADS_SIZE=$(get_dir_size "$BACKEND_DIR/data/uploads")
EXPORTS_SIZE=$(get_dir_size "$BACKEND_DIR/data/exports")
CHROMA_SIZE=$(get_dir_size "$BACKEND_DIR/data/chroma_db")
LOGS_SIZE=$(get_dir_size "$BACKEND_DIR/logs")
VENV_SIZE=$(get_dir_size "$BACKEND_DIR/venv")
NODE_SIZE=$(get_dir_size "$FRONTEND_DIR/node_modules")

echo "Current Storage Usage:"
echo "  Uploads:      $UPLOADS_SIZE"
echo "  Exports:      $EXPORTS_SIZE"
echo "  ChromaDB:     $CHROMA_SIZE"
echo "  Logs:         $LOGS_SIZE"
echo "  Venv:         $VENV_SIZE"
if [ "$1" == "--all" ]; then
    echo "  Node Modules: $NODE_SIZE"
fi
echo ""

# Confirmation prompt
read -p "$(echo -e ${YELLOW}Are you sure you want to clean up? [y/N]: ${NC})" -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${RED}Cleanup cancelled.${NC}"
    exit 1
fi

echo ""
print_status "Starting cleanup..."
echo ""

# ==================== BACKEND CLEANUP ====================
print_status "Cleaning Backend..."

# Clean uploads
if [ -d "$BACKEND_DIR/data/uploads" ]; then
    rm -rf "$BACKEND_DIR/data/uploads"/*
    print_success "Cleared uploads directory"
else
    print_error "Uploads directory not found"
fi

# Clean exports
if [ -d "$BACKEND_DIR/data/exports" ]; then
    rm -rf "$BACKEND_DIR/data/exports"/*
    print_success "Cleared exports directory"
else
    print_error "Exports directory not found"
fi

# Clean ChromaDB
if [ -d "$BACKEND_DIR/data/chromadb" ]; then
    rm -rf "$BACKEND_DIR/data/chromadb"
    print_success "Cleared ChromaDB data"
else
    print_error "ChromaDB directory not found"
fi

# Clean logs
if [ -d "$BACKEND_DIR/logs" ]; then
    rm -rf "$BACKEND_DIR/logs"/*
    print_success "Cleared log files"
else
    print_error "Logs directory not found"
fi

# Clean Python cache
print_status "Cleaning Python cache files..."
find "$BACKEND_DIR" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find "$BACKEND_DIR" -type f -name "*.pyc" -delete 2>/dev/null
find "$BACKEND_DIR" -type f -name "*.pyo" -delete 2>/dev/null
find "$BACKEND_DIR" -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null
print_success "Cleared Python cache files"

# Clean virtual environment
if [ -d "$BACKEND_DIR/venv" ]; then
    print_status "Removing virtual environment..."
    rm -rf "$BACKEND_DIR/venv"
    print_success "Removed virtual environment"
fi

# ==================== FRONTEND CLEANUP (Optional) ====================
if [ "$1" == "--all" ]; then
    print_status "Cleaning Frontend (--all flag detected)..."
    
    if [ -d "$FRONTEND_DIR/node_modules" ]; then
        print_status "Removing node_modules..."
        rm -rf "$FRONTEND_DIR/node_modules"
        print_success "Removed node_modules"
    fi
    
    if [ -d "$FRONTEND_DIR/.next" ]; then
        rm -rf "$FRONTEND_DIR/.next"
        print_success "Cleared Next.js cache"
    fi
    
    if [ -d "$FRONTEND_DIR/build" ]; then
        rm -rf "$FRONTEND_DIR/build"
        print_success "Cleared build directory"
    fi
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          Cleanup Completed Successfully!       ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Post-cleanup instructions
echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo "1. Recreate virtual environment:"
echo -e "   ${BLUE}cd backend${NC}"
echo -e "   ${BLUE}python3 -m venv venv${NC}"
echo -e "   ${BLUE}source venv/bin/activate${NC}  # On Unix/Mac"
echo -e "   ${BLUE}pip install -r requirements.txt${NC}"
echo ""

if [ "$1" == "--all" ]; then
    echo "2. Reinstall frontend dependencies:"
    echo -e "   ${BLUE}cd frontend${NC}"
    echo -e "   ${BLUE}npm install${NC}"
    echo ""
fi

echo -e "${GREEN}Your project is now clean and ready to share! 🎉${NC}"

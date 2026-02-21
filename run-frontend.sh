#!/bin/bash

# QA Test Case Generator - Frontend Runner (Mac/Linux)

cd "$(dirname "$0")/frontend"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Error: node_modules not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

echo "Starting frontend development server..."
echo "Application will be available at: http://localhost:3000"
echo ""

# Start React development server
npm start

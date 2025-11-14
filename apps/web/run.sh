#!/bin/bash

# ===========================================
# Frontend - Run Script
# Runs in background with logging
# ===========================================

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_DIR="$ROOT_DIR/logs"
LOG_FILE="$LOG_DIR/frontend.log"
PID_FILE="$LOG_DIR/frontend.pid"

# Create log directory
mkdir -p "$LOG_DIR"

echo -e "${GREEN}🚀 Starting Frontend (Next.js)...${NC}"
echo ""

# Check if already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Frontend is already running (PID: $OLD_PID)${NC}"
        echo "   To stop: bash stop.sh"
        echo "   To view logs: tail -f $LOG_FILE"
        exit 1
    else
        rm -f "$PID_FILE"
    fi
fi

# Set environment variables
export NEXT_PUBLIC_API_URL="http://localhost:8000"
export NODE_ENV="development"

echo "🔍 Checking backend services..."

# Check if Gateway is running
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API Gateway (8000)${NC}"
else
    echo -e "${YELLOW}⚠️  API Gateway (8000) not responding${NC}"
    echo "   Frontend will start, but API calls may fail."
fi

echo ""
echo "🚀 Starting Next.js development server on port 3000..."

# Start Next.js in background
cd "$SCRIPT_DIR"
nohup npm run dev > "$LOG_FILE" 2>&1 &

# Save PID
echo $! > "$PID_FILE"
PID=$(cat "$PID_FILE")

# Wait for Next.js to start
sleep 5

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend started successfully!${NC}"
    echo ""
    echo "📋 Service Information:"
    echo "   • PID:          $PID"
    echo "   • Port:         3000"
    echo "   • Log File:     $LOG_FILE"
    echo ""
    echo "🌐 Frontend URLs:"
    echo "   • Home:         http://localhost:3000"
    echo "   • API Gateway:  http://localhost:8000"
    echo ""
    echo "📋 Commands:"
    echo "   • View logs:    tail -f $LOG_FILE"
    echo "   • Stop service: bash stop.sh"
    echo ""
else
    echo -e "${RED}❌ Failed to start frontend!${NC}"
    echo "   Check logs: $LOG_FILE"
    rm -f "$PID_FILE"
    exit 1
fi


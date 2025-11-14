#!/bin/bash

# ===========================================
# Notification Service - Stop Script
# Gracefully stops the service
# ===========================================

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_DIR="$ROOT_DIR/logs"
PID_FILE="$LOG_DIR/notification-service.pid"

echo -e "${YELLOW}🛑 Stopping Notification Service...${NC}"
echo ""

# Check if PID file exists
if [ ! -f "$PID_FILE" ]; then
    echo -e "${YELLOW}⚠️  Notification Service is not running (no PID file found)${NC}"
    exit 0
fi

# Read PID
PID=$(cat "$PID_FILE")

# Check if process is running
if ! ps -p $PID > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Notification Service is not running (PID $PID not found)${NC}"
    rm -f "$PID_FILE"
    exit 0
fi

# Kill process
echo "   Stopping process (PID: $PID)..."
kill $PID

# Wait for process to stop
for i in {1..10}; do
    if ! ps -p $PID > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Notification Service stopped successfully!${NC}"
        rm -f "$PID_FILE"
        exit 0
    fi
    sleep 1
done

# Force kill if still running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Force killing process...${NC}"
    kill -9 $PID
    sleep 1
    
    if ! ps -p $PID > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Notification Service stopped (force killed)${NC}"
        rm -f "$PID_FILE"
    else
        echo -e "${RED}❌ Failed to stop service!${NC}"
        exit 1
    fi
fi


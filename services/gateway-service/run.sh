#!/bin/bash

# ===========================================
# Gateway Service - Run Script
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
LOG_FILE="$LOG_DIR/gateway-service.log"
PID_FILE="$LOG_DIR/gateway-service.pid"

# Create log directory
mkdir -p "$LOG_DIR"

echo -e "${GREEN}🚀 Starting API Gateway...${NC}"
echo ""

# Check if already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Gateway Service is already running (PID: $OLD_PID)${NC}"
        echo "   To stop: bash stop.sh"
        echo "   To view logs: tail -f $LOG_FILE"
        exit 1
    else
        rm -f "$PID_FILE"
    fi
fi

# Set environment variables
export USER_SERVICE_URL="http://localhost:8001"
export PRODUCT_SERVICE_URL="http://localhost:8002"
export ORDER_SERVICE_URL="http://localhost:8003"
export JWT_SECRET_KEY="dev-secret-key-change-in-production-min-32-characters-long"
export JWT_ALGORITHM="HS256"
export REDIS_URL="redis://localhost:6379/3"
export ENVIRONMENT="development"
export DEBUG="true"
export LOG_LEVEL="INFO"

echo "🔍 Checking backend services..."

# Check if backend services are running
services_ok=true

if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ User Service (8001)${NC}"
else
    echo -e "${YELLOW}⚠️  User Service (8001) not responding${NC}"
    services_ok=false
fi

if curl -s http://localhost:8002/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Product Service (8002)${NC}"
else
    echo -e "${YELLOW}⚠️  Product Service (8002) not responding${NC}"
    services_ok=false
fi

if curl -s http://localhost:8003/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Order Service (8003)${NC}"
else
    echo -e "${YELLOW}⚠️  Order Service (8003) not responding${NC}"
    services_ok=false
fi

if [ "$services_ok" = false ]; then
    echo ""
    echo -e "${YELLOW}⚠️  Some backend services are not running.${NC}"
    echo "   Gateway will start, but requests may fail."
    echo ""
fi

echo ""
echo "🚀 Starting API Gateway on port 8000..."

# Start server in background
cd "$SCRIPT_DIR"
nohup uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 \
    > "$LOG_FILE" 2>&1 &

# Save PID
echo $! > "$PID_FILE"
PID=$(cat "$PID_FILE")

# Wait a moment for server to start
sleep 3

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API Gateway started successfully!${NC}"
    echo ""
    echo "📋 Service Information:"
    echo "   • PID:          $PID"
    echo "   • Port:         8000"
    echo "   • Log File:     $LOG_FILE"
    echo ""
    echo "🌐 Gateway URLs:"
    echo "   • API Docs:     http://localhost:8000/docs"
    echo "   • Health Check: http://localhost:8000/health"
    echo "   • Metrics:      http://localhost:8000/metrics"
    echo ""
    echo "🔀 Proxy Routes:"
    echo "   • Auth:         /api/v1/auth/* → User Service"
    echo "   • Products:     /api/v1/products/* → Product Service"
    echo "   • Orders:       /api/v1/orders/* → Order Service"
    echo ""
    echo "📋 Commands:"
    echo "   • View logs:    tail -f $LOG_FILE"
    echo "   • Stop service: bash stop.sh"
    echo ""
else
    echo -e "${RED}❌ Failed to start service!${NC}"
    echo "   Check logs: $LOG_FILE"
    rm -f "$PID_FILE"
    exit 1
fi


#!/bin/bash

# ===========================================
# Order Service - Run Script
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
LOG_FILE="$LOG_DIR/order-service.log"
PID_FILE="$LOG_DIR/order-service.pid"

# Create log directory
mkdir -p "$LOG_DIR"

echo -e "${GREEN}🚀 Starting Order Service...${NC}"
echo ""

# Check if already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Order Service is already running (PID: $OLD_PID)${NC}"
        echo "   To stop: bash stop.sh"
        echo "   To view logs: tail -f $LOG_FILE"
        exit 1
    else
        rm -f "$PID_FILE"
    fi
fi

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/order_db"
export REDIS_URL="redis://localhost:6379/2"
export RABBITMQ_URL="amqp://guest:guest@localhost:5672/"
export PRODUCT_SERVICE_URL="http://localhost:8002"
export USER_SERVICE_URL="http://localhost:8001"
export ENVIRONMENT="development"
export DEBUG="true"
export LOG_LEVEL="INFO"

# Run database migrations
echo "📦 Running database migrations..."
cd "$SCRIPT_DIR"
uv run alembic upgrade head >> "$LOG_FILE" 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Migrations applied!${NC}"
else
    echo -e "${RED}❌ Migration failed! Check logs: $LOG_FILE${NC}"
    exit 1
fi

echo ""
echo "🚀 Starting FastAPI server on port 8003..."

# Start server in background
nohup uv run uvicorn app.main:app --host 0.0.0.0 --port 8003 \
    > "$LOG_FILE" 2>&1 &

# Save PID
echo $! > "$PID_FILE"
PID=$(cat "$PID_FILE")

# Wait a moment for server to start
sleep 3

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Order Service started successfully!${NC}"
    echo ""
    echo "📋 Service Information:"
    echo "   • PID:          $PID"
    echo "   • Port:         8003"
    echo "   • Log File:     $LOG_FILE"
    echo ""
    echo "🌐 Service URLs:"
    echo "   • API Docs:     http://localhost:8003/docs"
    echo "   • ReDoc:        http://localhost:8003/redoc"
    echo "   • Health Check: http://localhost:8003/health"
    echo "   • Metrics:      http://localhost:8003/metrics"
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


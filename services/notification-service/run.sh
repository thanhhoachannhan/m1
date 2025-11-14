#!/bin/bash

# ===========================================
# Notification Service - Run Script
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
LOG_FILE="$LOG_DIR/notification-service.log"
PID_FILE="$LOG_DIR/notification-service.pid"

# Create log directory
mkdir -p "$LOG_DIR"

echo -e "${GREEN}🚀 Starting Notification Service...${NC}"
echo ""

# Check if already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Notification Service is already running (PID: $OLD_PID)${NC}"
        echo "   To stop: bash stop.sh"
        echo "   To view logs: tail -f $LOG_FILE"
        exit 1
    else
        rm -f "$PID_FILE"
    fi
fi

# Set environment variables
export RABBITMQ_URL="amqp://guest:guest@localhost:5672/"
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER=""
export SMTP_PASSWORD=""
export FROM_EMAIL="noreply@ecommerce.com"
export MOCK_MODE="true"
export ENVIRONMENT="development"
export LOG_LEVEL="INFO"

echo "📦 Checking RabbitMQ connection..."
# Check if RabbitMQ is accessible (optional check)
if command -v rabbitmqctl &> /dev/null; then
    echo -e "${GREEN}✅ RabbitMQ check passed!${NC}"
else
    echo -e "${YELLOW}⚠️  RabbitMQ CLI not found, skipping check${NC}"
fi

echo ""
echo "🚀 Starting Notification Service (RabbitMQ Consumer)..."

# Start service in background
cd "$SCRIPT_DIR"
nohup uv run python -m app.main \
    > "$LOG_FILE" 2>&1 &

# Save PID
echo $! > "$PID_FILE"
PID=$(cat "$PID_FILE")

# Wait a moment for service to start
sleep 2

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Notification Service started successfully!${NC}"
    echo ""
    echo "📋 Service Information:"
    echo "   • PID:          $PID"
    echo "   • Type:         RabbitMQ Consumer"
    echo "   • Log File:     $LOG_FILE"
    echo ""
    echo "📨 Subscribed to Events:"
    echo "   • order.created"
    echo "   • order.shipped"
    echo "   • order.delivered"
    echo "   • order.cancelled"
    echo "   • payment.completed"
    echo "   • payment.failed"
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


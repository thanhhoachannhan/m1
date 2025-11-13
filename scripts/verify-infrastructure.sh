#!/bin/bash

# ===========================================
# Infrastructure Verification Script
# ===========================================

echo "🔍 Verifying infrastructure services..."
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if docker-compose is running
if ! docker compose ps &> /dev/null; then
    echo -e "${RED}❌ Docker Compose services not found${NC}"
    echo "   Run: make infra-up"
    exit 1
fi

echo "📊 Service Status:"
echo "════════════════════════════════════════"

# Function to check service
check_service() {
    SERVICE=$1
    PORT=$2
    EXPECTED=$3
    
    # Check if container is running
    if docker compose ps $SERVICE | grep -q "Up"; then
        echo -e "${GREEN}✅ $SERVICE${NC} - Running"
        
        # Check port if provided
        if [ ! -z "$PORT" ]; then
            if nc -z localhost $PORT 2>/dev/null; then
                echo "   Port $PORT: Accessible"
            else
                echo -e "   ${YELLOW}⚠️  Port $PORT: Not accessible yet${NC}"
            fi
        fi
    else
        echo -e "${RED}❌ $SERVICE${NC} - Not running"
        return 1
    fi
}

# Check each service
check_service "postgres" "5432"
check_service "redis" "6379"
check_service "rabbitmq" "5672"
check_service "minio" "9000"
check_service "prometheus" "9090"
check_service "grafana" "3001"

echo ""
echo "════════════════════════════════════════"
echo ""
echo "🌐 Service URLs:"
echo "   • PostgreSQL:  localhost:5432"
echo "   • Redis:       localhost:6379"
echo "   • RabbitMQ UI: http://localhost:15672"
echo "   • MinIO:       http://localhost:9001"
echo "   • Prometheus:  http://localhost:9090"
echo "   • Grafana:     http://localhost:3001"
echo ""
echo "🔐 Default Credentials:"
echo "   • RabbitMQ:    guest / guest"
echo "   • MinIO:       minioadmin / minioadmin"
echo "   • Grafana:     admin / admin"
echo ""

# Check database creation
echo "💾 Checking databases..."
if docker compose exec -T postgres psql -U postgres -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw "user_db"; then
    echo -e "${GREEN}✅ user_db${NC} - Created"
else
    echo -e "${YELLOW}⚠️  user_db${NC} - Not found (will be created on first run)"
fi

if docker compose exec -T postgres psql -U postgres -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw "product_db"; then
    echo -e "${GREEN}✅ product_db${NC} - Created"
else
    echo -e "${YELLOW}⚠️  product_db${NC} - Not found"
fi

if docker compose exec -T postgres psql -U postgres -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw "order_db"; then
    echo -e "${GREEN}✅ order_db${NC} - Created"
else
    echo -e "${YELLOW}⚠️  order_db${NC} - Not found"
fi

echo ""
echo "🎉 Infrastructure verification complete!"


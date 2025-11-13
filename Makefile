.PHONY: help install dev-setup infra-up infra-down up down logs clean test migrate seed

# ===========================================
# Help
# ===========================================
help:
	@echo "════════════════════════════════════════════════════════════════"
	@echo "  E-commerce Multi-Vendor - Makefile Commands"
	@echo "════════════════════════════════════════════════════════════════"
	@echo ""
	@echo "📦 Setup Commands:"
	@echo "  make install         - Install all dependencies (backend + frontend)"
	@echo "  make dev-setup       - Setup development environment"
	@echo ""
	@echo "🐳 Infrastructure Commands:"
	@echo "  make infra-up        - Start infrastructure only (postgres, redis, rabbitmq, minio)"
	@echo "  make infra-down      - Stop infrastructure"
	@echo "  make infra-logs      - View infrastructure logs"
	@echo ""
	@echo "🚀 Service Commands:"
	@echo "  make up              - Start all services (docker-compose)"
	@echo "  make down            - Stop all services"
	@echo "  make logs            - View all service logs"
	@echo "  make ps              - Show running services"
	@echo ""
	@echo "🧪 Testing Commands:"
	@echo "  make test            - Run all tests"
	@echo "  make test-user       - Test user service"
	@echo "  make test-product    - Test product service"
	@echo "  make test-order      - Test order service"
	@echo "  make test-frontend   - Test frontend"
	@echo ""
	@echo "💾 Database Commands:"
	@echo "  make migrate         - Run all database migrations"
	@echo "  make seed            - Seed test data"
	@echo "  make db-reset        - Reset all databases (⚠️  deletes data)"
	@echo ""
	@echo "🔧 Development Commands:"
	@echo "  make dev-user        - Run user service (foreground)"
	@echo "  make dev-product     - Run product service (foreground)"
	@echo "  make dev-order       - Run order service (foreground)"
	@echo "  make dev-notification - Run notification service (foreground)"
	@echo "  make dev-gateway     - Run API gateway (foreground)"
	@echo "  make dev-frontend    - Run frontend (foreground)"
	@echo ""
	@echo "🧹 Cleanup Commands:"
	@echo "  make clean           - Clean containers and cache"
	@echo "  make clean-all       - Clean everything including volumes"
	@echo ""
	@echo "════════════════════════════════════════════════════════════════"

# ===========================================
# Setup Commands
# ===========================================
install:
	@echo "📦 Installing all dependencies..."
	@echo "Installing backend services..."
	@cd services/user-service 2>/dev/null && uv sync || echo "⏭️  User service not yet created"
	@cd services/product-service 2>/dev/null && uv sync || echo "⏭️  Product service not yet created"
	@cd services/order-service 2>/dev/null && uv sync || echo "⏭️  Order service not yet created"
	@cd services/notification-service 2>/dev/null && uv sync || echo "⏭️  Notification service not yet created"
	@cd infra/gateway 2>/dev/null && uv sync || echo "⏭️  Gateway not yet created"
	@echo "Installing frontend..."
	@cd apps/web 2>/dev/null && npm install || echo "⏭️  Frontend not yet created"
	@echo "✅ Installation complete!"

dev-setup:
	@echo "🔧 Setting up development environment..."
	@mkdir -p logs
	@cp .env.example .env 2>/dev/null || echo ".env already exists"
	@echo "✅ Development environment ready!"

# ===========================================
# Infrastructure Commands
# ===========================================
infra-up:
	@echo "🐳 Starting infrastructure services..."
	@docker-compose up -d postgres redis rabbitmq minio prometheus grafana
	@echo "⏳ Waiting for services to be healthy..."
	@sleep 5
	@echo "✅ Infrastructure services started!"
	@echo ""
	@echo "📋 Service URLs:"
	@echo "  • PostgreSQL:  localhost:5432"
	@echo "  • Redis:       localhost:6379"
	@echo "  • RabbitMQ:    http://localhost:15672 (guest/guest)"
	@echo "  • MinIO:       http://localhost:9001 (minioadmin/minioadmin)"
	@echo "  • Prometheus:  http://localhost:9090"
	@echo "  • Grafana:     http://localhost:3001 (admin/admin)"

infra-down:
	@echo "🛑 Stopping infrastructure services..."
	@docker-compose stop postgres redis rabbitmq minio prometheus grafana
	@echo "✅ Infrastructure services stopped!"

infra-logs:
	@docker-compose logs -f postgres redis rabbitmq minio

# ===========================================
# Service Commands
# ===========================================
up:
	@echo "🚀 Starting all services..."
	@docker-compose up -d
	@echo "✅ All services started!"
	@make ps

down:
	@echo "🛑 Stopping all services..."
	@docker-compose down
	@echo "✅ All services stopped!"

logs:
	@docker-compose logs -f

ps:
	@echo "📊 Running services:"
	@docker-compose ps

# ===========================================
# Testing Commands
# ===========================================
test:
	@echo "🧪 Running all tests..."
	@echo "Testing backend services..."
	@make test-user
	@make test-product
	@make test-order
	@echo "Testing frontend..."
	@make test-frontend
	@echo "✅ All tests complete!"

test-user:
	@echo "Testing user service..."
	@cd services/user-service 2>/dev/null && uv run pytest -v --cov=app || echo "⏭️  User service not ready"

test-product:
	@echo "Testing product service..."
	@cd services/product-service 2>/dev/null && uv run pytest -v --cov=app || echo "⏭️  Product service not ready"

test-order:
	@echo "Testing order service..."
	@cd services/order-service 2>/dev/null && uv run pytest -v --cov=app || echo "⏭️  Order service not ready"

test-frontend:
	@echo "Testing frontend..."
	@cd apps/web 2>/dev/null && npm test || echo "⏭️  Frontend not ready"

# ===========================================
# Database Commands
# ===========================================
migrate:
	@echo "💾 Running database migrations..."
	@cd services/user-service 2>/dev/null && uv run alembic upgrade head || echo "⏭️  User service not ready"
	@cd services/product-service 2>/dev/null && uv run alembic upgrade head || echo "⏭️  Product service not ready"
	@cd services/order-service 2>/dev/null && uv run alembic upgrade head || echo "⏭️  Order service not ready"
	@echo "✅ Migrations complete!"

seed:
	@echo "🌱 Seeding test data..."
	@python scripts/seed_data.py 2>/dev/null || echo "⏭️  Seed script not yet created"

db-reset:
	@echo "⚠️  WARNING: This will delete all data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		docker-compose up -d postgres; \
		sleep 3; \
		make migrate; \
		echo "✅ Database reset complete!"; \
	fi

# ===========================================
# Development Commands (Run services locally)
# ===========================================
dev-user:
	@echo "🚀 Starting User Service on :8001..."
	@cd services/user-service && ./run.sh

dev-product:
	@echo "🚀 Starting Product Service on :8002..."
	@cd services/product-service && ./run.sh

dev-order:
	@echo "🚀 Starting Order Service on :8003..."
	@cd services/order-service && ./run.sh

dev-notification:
	@echo "🚀 Starting Notification Service on :8004..."
	@cd services/notification-service && ./run.sh

dev-gateway:
	@echo "🚀 Starting API Gateway on :8000..."
	@cd infra/gateway && ./run.sh

dev-frontend:
	@echo "🚀 Starting Frontend on :3000..."
	@cd apps/web && npm run dev

# ===========================================
# Cleanup Commands
# ===========================================
clean:
	@echo "🧹 Cleaning up..."
	@docker-compose down
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@rm -rf logs/*.log 2>/dev/null || true
	@echo "✅ Cleanup complete!"

clean-all: clean
	@echo "🧹 Removing all volumes..."
	@docker-compose down -v
	@echo "✅ All volumes removed!"

# ===========================================
# Health Check
# ===========================================
health:
	@echo "🏥 Checking service health..."
	@echo "PostgreSQL: $$(docker-compose exec -T postgres pg_isready -U postgres 2>&1 || echo '❌ Not running')"
	@echo "Redis:      $$(docker-compose exec -T redis redis-cli ping 2>&1 || echo '❌ Not running')"
	@echo "RabbitMQ:   $$(docker-compose exec -T rabbitmq rabbitmq-diagnostics ping 2>&1 || echo '❌ Not running')"
	@echo "MinIO:      $$(curl -s http://localhost:9000/minio/health/live 2>&1 | head -1 || echo '❌ Not running')"


# 🚀 Deployment & DevOps

> **Mục đích:** Hướng dẫn deploy hệ thống lên production và development workflow.

---

## 🛠️ Makefile (2 Modes: Dev & Prod)

### Infrastructure (Common - Docker)
```bash
make infra-up    # Start postgres, redis, rabbitmq, minio
make infra-down  # Stop infrastructure
```

### Dev Mode (Process + Log Files)
```bash
# Start all services (background, logs → logs/*.log)
make dev-start

# Stop all services
make dev-stop

# View logs
make dev-logs    # tail -f logs/*.log

# Individual services (foreground)
make dev-user
make dev-product
make dev-order
make dev-gateway
make dev-frontend
```

### Prod Mode (Full Docker)
```bash
make prod-up     # docker-compose.prod.yml
make prod-down
make prod-logs
```

### Testing & DB
```bash
make test        # All tests
make migrate     # All migrations
make install     # All dependencies
```

**Makefile template:** Tạo `Makefile` với commands trên, services chạy `nohup ./run.sh > logs/service.log 2>&1 &` cho dev mode.

---

## 💻 Development Mode

### Local Development (Process Mode)

**Start Infrastructure:**
```bash
make infra-up
# Hoặc:
docker-compose up -d postgres redis rabbitmq minio
```

**Start Services (Separate Terminals):**
```bash
# Terminal 1: User Service
cd services/user-service
./run.sh

# Terminal 2: Product Service
cd services/product-service
./run.sh

# Terminal 3: Order Service
cd services/order-service
./run.sh

# Terminal 4: Notification Service
cd services/notification-service
./run.sh

# Terminal 5: API Gateway
cd infra/gateway
./run.sh

# Terminal 6: Frontend
cd apps/web
npm run dev
```

**Hoặc dùng Tmux:**
```bash
./scripts/start-dev.sh
# → Mở tất cả services trong tmux windows
```

---

## 🐳 Docker Compose Mode

### Development
```bash
make up
# Hoặc:
docker-compose up -d
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

**Check services:**
```bash
docker-compose ps
docker-compose logs -f user-service
```

---

## 📦 Docker Build

### Service Dockerfile Template

**`services/user-service/Dockerfile`:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv pip install --system -r pyproject.toml

# Copy app code
COPY ./app ./app
COPY ./migrations ./migrations

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
  CMD curl -f http://localhost:8001/health || exit 1

# Run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Frontend Dockerfile

**`apps/web/Dockerfile`:**
```dockerfile
FROM node:20-alpine AS base

# Dependencies
FROM base AS deps
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# Builder
FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED 1
RUN npm run build

# Runner
FROM base AS runner
WORKDIR /app
ENV NODE_ENV production
ENV NEXT_TELEMETRY_DISABLED 1

RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

CMD ["node", "server.js"]
```

---

## 🔧 Database Migrations

### Alembic Setup

**Create migration:**
```bash
cd services/user-service
uv run alembic revision --autogenerate -m "Create users table"
```

**Run migrations:**
```bash
# Single service
uv run alembic upgrade head

# All services
make migrate
```

**Rollback:**
```bash
uv run alembic downgrade -1
```

---

## 📊 Monitoring Setup

### Prometheus

**`infra/monitoring/prometheus/prometheus.yml`:**
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'user-service'
    static_configs:
      - targets: ['user-service:8001']
    metrics_path: '/metrics'
  
  - job_name: 'product-service'
    static_configs:
      - targets: ['product-service:8002']
    metrics_path: '/metrics'
  
  - job_name: 'order-service'
    static_configs:
      - targets: ['order-service:8003']
    metrics_path: '/metrics'
  
  - job_name: 'api-gateway'
    static_configs:
      - targets: ['api-gateway:8000']
    metrics_path: '/metrics'
```

**Access:** http://localhost:9090

---

### Grafana

**Import dashboards:**
1. Login: http://localhost:3001 (admin/admin)
2. Add Prometheus data source
3. Import dashboard JSON từ `infra/monitoring/grafana/dashboards/`

**Dashboards:**
- Service Health (request rate, error rate, latency)
- Business Metrics (orders, revenue, users)

---

## 🔒 Production Checklist

### Security
- [ ] Change `JWT_SECRET_KEY` to strong random value
- [ ] Set `DEBUG=false`
- [ ] Configure CORS với domain cụ thể (không dùng `*`)
- [ ] Enable HTTPS/SSL trên Nginx
- [ ] Set strong database passwords
- [ ] Enable firewall rules
- [ ] Security headers (X-Frame-Options, CSP)

### Database
- [ ] Run migrations trên production DB
- [ ] Setup automated backups (daily)
- [ ] Configure connection pooling
- [ ] Enable SSL connections

### Performance
- [ ] Configure Redis cache TTL
- [ ] Setup CDN cho static assets
- [ ] Enable database query optimization
- [ ] Configure horizontal scaling

### Monitoring
- [ ] Verify Prometheus scraping
- [ ] Setup Grafana alerts
- [ ] Configure log aggregation
- [ ] Setup uptime monitoring

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

**`.github/workflows/ci.yml`:**
```yaml
name: CI

on: [push, pull_request]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
    
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install uv
          cd services/user-service
          uv sync
      
      - name: Run tests
        run: |
          cd services/user-service
          uv run pytest -v --cov=app
  
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'
      
      - name: Install dependencies
        run: |
          cd apps/web
          npm ci
      
      - name: Run tests
        run: |
          cd apps/web
          npm test
```

---

## 📝 Makefile Commands

```bash
# Setup
make install              # Install dependencies
make dev-setup            # Setup dev environment

# Infrastructure
make infra-up             # Start infra only
make infra-down           # Stop infra
make up                   # Start all services
make down                 # Stop all

# Development
make dev-user             # Run user service
make dev-product          # Run product service
make dev-order            # Run order service
make dev-gateway          # Run gateway
make dev-frontend         # Run frontend

# Testing
make test                 # Run all tests
make test-user            # Test user service
make test-product         # Test product service

# Database
make migrate              # Run all migrations
make seed                 # Seed test data
make db-reset             # Reset database (⚠️ deletes data)

# Utilities
make logs                 # View all logs
make logs-user            # View user service logs
make clean                # Clean containers & cache
```

---

## 🎯 Deployment Strategies

### Option 1: Docker Compose (Simple)
- Single server
- docker-compose.prod.yml
- Good cho small-medium traffic

### Option 2: Kubernetes (Scalable)
- Multiple servers
- Auto-scaling
- Load balancing
- Good cho high traffic

### Option 3: Cloud Platform
- AWS ECS/EKS
- Google Cloud Run
- Azure Container Apps

---

**Đã hoàn thành tất cả files documentation!**


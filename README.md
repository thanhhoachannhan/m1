# 🛒 E-commerce Multi-Vendor Platform

Nền tảng thương mại điện tử đa người bán (Multi-Vendor Marketplace) được xây dựng với Microservices Architecture.

## 📋 Tổng Quan

- **Kiến trúc:** Microservices với Domain-Driven Design (DDD)
- **Backend:** Python FastAPI + PostgreSQL
- **Frontend:** Next.js 14 (App Router) + Redux Toolkit + Shadcn/UI
- **Message Queue:** RabbitMQ (Event-Driven)
- **Cache:** Redis
- **Object Storage:** MinIO
- **API Gateway:** 2-tier (Nginx + FastAPI)
- **Monitoring:** Prometheus + Grafana

## 🏗️ Kiến Trúc Hệ Thống

```
┌─────────────┐
│   Clients   │
│  (Browser)  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐      ┌──────────────────┐
│  Nginx (L1)     │      │  Next.js         │
│  SSL/Rate Limit │      │  Frontend        │
└────────┬────────┘      │  :3000           │
         │               └──────────────────┘
         ▼
┌─────────────────────────┐
│  API Gateway (L2)       │
│  FastAPI - JWT/Auth     │
│  :8000                  │
└──────────┬──────────────┘
           │
    ┌──────┴──────┬──────────────┐
    ▼             ▼              ▼
┌─────────┐  ┌──────────┐  ┌──────────┐
│  User   │  │ Product  │  │  Order   │
│ Service │  │ Service  │  │ Service  │
│  :8001  │  │  :8002   │  │  :8003   │
└────┬────┘  └─────┬────┘  └─────┬────┘
     │            │              │
     └────────────┴──────────────┘
                  │
                  ▼
          ┌───────────────┐
          │  Notification │
          │    Service    │
          │     :8004     │
          └───────┬───────┘
                  │
                  ▼
            ┌──────────┐
            │ RabbitMQ │
            └──────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Node.js 20+
- Make (optional)

### 1. Clone Repository

```bash
git clone <repository-url>
cd ecommerce-microservices
```

### 2. Setup Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Start Infrastructure

```bash
# Using Make (recommended)
make infra-up

# Or using Docker Compose directly
docker-compose up -d postgres redis rabbitmq minio prometheus grafana
```

### 4. Verify Services

```bash
make health
```

**Service URLs:**
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- RabbitMQ: http://localhost:15672 (guest/guest)
- MinIO: http://localhost:9001 (minioadmin/minioadmin)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)

### 5. Install Dependencies

```bash
make install
```

### 6. Run Migrations

```bash
make migrate
```

### 7. Start Services

**Option A: Using Docker Compose**
```bash
make up
```

**Option B: Run Locally (Development)**
```bash
# Terminal 1: User Service
make dev-user

# Terminal 2: Product Service
make dev-product

# Terminal 3: Order Service
make dev-order

# Terminal 4: Notification Service
make dev-notification

# Terminal 5: API Gateway
make dev-gateway

# Terminal 6: Frontend
make dev-frontend
```

## 📚 Documentation

Đầy đủ documentation nằm trong folder `_md/docs/`:

1. [00-index.md](_md/docs/00-index.md) - Mục lục
2. [01-overview.md](_md/docs/01-overview.md) - Tổng quan hệ thống
3. [02-business-logic.md](_md/docs/02-business-logic.md) - Logic nghiệp vụ chi tiết
4. [03-architecture.md](_md/docs/03-architecture.md) - Kiến trúc microservices
5. [04-tech-stack.md](_md/docs/04-tech-stack.md) - Tech stack & versions
6. [05-database.md](_md/docs/05-database.md) - Database schema
7. [06-api-specification.md](_md/docs/06-api-specification.md) - API endpoints
8. [07-ddd-architecture.md](_md/docs/07-ddd-architecture.md) - DDD patterns
9. [08-frontend.md](_md/docs/08-frontend.md) - Frontend implementation
10. [09-gateway.md](_md/docs/09-gateway.md) - API Gateway
11. [10-testing.md](_md/docs/10-testing.md) - Testing strategy
12. [11-deployment.md](_md/docs/11-deployment.md) - Deployment guide
13. [12-implementation-checklist.md](_md/docs/12-implementation-checklist.md) - Implementation checklist

## 🧪 Testing

```bash
# Run all tests
make test

# Test specific service
make test-user
make test-product
make test-order
make test-frontend
```

## 📦 Project Structure

```
ecommerce-microservices/
├── _md/                          # Documentation
│   └── docs/
├── apps/
│   └── web/                      # Frontend (Next.js)
├── services/                     # Backend microservices
│   ├── user-service/
│   ├── product-service/
│   ├── order-service/
│   └── notification-service/
├── infra/
│   ├── gateway/                  # API Gateway (FastAPI)
│   ├── docker/                   # Docker configs
│   │   └── nginx/
│   └── monitoring/               # Prometheus + Grafana
├── scripts/                      # Utility scripts
├── shared/                       # Shared code/libraries
├── logs/                         # Log files
├── docker-compose.yml
├── Makefile
└── README.md
```

## 🛠️ Makefile Commands

```bash
make help              # Show all available commands
make install           # Install all dependencies
make infra-up          # Start infrastructure
make up                # Start all services
make down              # Stop all services
make logs              # View logs
make test              # Run tests
make migrate           # Run database migrations
make clean             # Clean up containers
```

## 🎯 Services

### Backend Services

| Service | Port | Description |
|---------|------|-------------|
| User Service | 8001 | Authentication, user management |
| Product Service | 8002 | Product CRUD, categories, images |
| Order Service | 8003 | Order processing, multi-vendor |
| Notification Service | 8004 | Email notifications (RabbitMQ consumer) |
| API Gateway | 8000 | JWT validation, routing, circuit breaker |

### Infrastructure

| Service | Port | Description |
|---------|------|-------------|
| PostgreSQL | 5432 | Database (user_db, product_db, order_db) |
| Redis | 6379 | Cache & session storage |
| RabbitMQ | 5672, 15672 | Message queue + Management UI |
| MinIO | 9000, 9001 | Object storage + Console |
| Prometheus | 9090 | Metrics collection |
| Grafana | 3001 | Monitoring dashboards |

### Frontend

| Service | Port | Description |
|---------|------|-------------|
| Next.js | 3000 | Web application |

## 🔐 Default Credentials

**RabbitMQ:**
- Username: `guest`
- Password: `guest`
- URL: http://localhost:15672

**MinIO:**
- Username: `minioadmin`
- Password: `minioadmin`
- URL: http://localhost:9001

**Grafana:**
- Username: `admin`
- Password: `admin`
- URL: http://localhost:3001

**PostgreSQL:**
- Username: `postgres`
- Password: `postgres`
- Host: `localhost:5432`

## 📊 Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL 15+
- Redis 7+
- RabbitMQ 3.12+
- MinIO
- Pydantic v2
- PyJWT
- bcrypt

### Frontend
- Next.js 14 (App Router)
- TypeScript 5+
- Shadcn/UI
- Tailwind CSS 3+
- Redux Toolkit 2+
- React Hook Form + Zod
- Axios

### DevOps
- Docker & Docker Compose
- Nginx
- Prometheus
- Grafana
- Make

## 🏛️ Architecture Patterns

- **Microservices Architecture** - Independent services
- **Domain-Driven Design (DDD)** - 4-layer architecture
- **Event-Driven Architecture** - RabbitMQ messaging
- **Repository Pattern** - Data access abstraction
- **API Gateway Pattern** - 2-tier gateway
- **Circuit Breaker** - Fault tolerance
- **CQRS** (future) - Command Query Responsibility Segregation

## 📈 Development Workflow

1. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature
   ```

2. **Make changes & test**
   ```bash
   make test
   ```

3. **Run linting**
   ```bash
   cd services/user-service
   uv run ruff check .
   ```

4. **Commit & push**
   ```bash
   git add .
   git commit -m "feat: your feature description"
   git push origin feature/your-feature
   ```

5. **Create Pull Request**

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

### Port Already in Use
```bash
# Find process using port
lsof -i :8001  # macOS/Linux
netstat -ano | findstr :8001  # Windows

# Change port in .env
USER_SERVICE_PORT=8011
```

### Reset Everything
```bash
make clean-all
make infra-up
make migrate
```

## 📝 License

This project is licensed under the MIT License.

## 👥 Contributors

- Your Team

## 📞 Support

For issues and questions:
- GitHub Issues: [Your Repo Issues]
- Documentation: `_md/docs/`
- Email: support@example.com

---

**Built with ❤️ using Microservices Architecture**


# 🛒 Order Service

E-commerce Order Management Service với DDD Architecture.

## 📋 Features

- ✅ Order Creation với multi-vendor support
- ✅ Order Total Calculation (subtotal + tax + shipping - discount)
- ✅ Tax Calculation (10% VAT)
- ✅ Free Shipping (>= 500k VND)
- ✅ Order Status Management với validation
- ✅ Domain-Driven Design (DDD) architecture
- ✅ PostgreSQL + SQLAlchemy 2.0 (async)
- ✅ Alembic migrations

## 🚀 Quick Start

### 1. Start Service
```bash
bash run.sh
```

### 2. Stop Service
```bash
bash stop.sh
```

### 3. Test API
```bash
bash test-api.sh
```

## 🌐 Service URLs

| Endpoint | URL |
|----------|-----|
| API Docs | http://localhost:8003/docs |
| ReDoc | http://localhost:8003/redoc |
| Health Check | http://localhost:8003/health |
| Metrics | http://localhost:8003/metrics |

## 📂 Project Structure

```
order-service/
├── app/
│   ├── domain/              # Domain Layer
│   │   ├── entities/        # Order (Aggregate Root), OrderItem
│   │   ├── value_objects/   # Money, Address, OrderStatus
│   │   ├── events/          # OrderCreated, OrderConfirmed, OrderCancelled
│   │   ├── exceptions/      # OrderExceptions
│   │   └── repositories/    # IOrderRepository
│   ├── application/         # Application Layer
│   │   └── use_cases/       # CreateOrder, UpdateOrderStatus
│   ├── infrastructure/      # Infrastructure Layer
│   │   ├── persistence/     # Database, Models, Repositories
│   │   ├── external/        # ProductServiceClient, UserServiceClient
│   │   └── messaging/       # RabbitMQ Publisher
│   └── api/                 # API Layer
│       └── v1/              # FastAPI Endpoints
├── tests/
│   ├── unit/                # 33 tests ✅
│   ├── integration/         # Integration Tests
│   └── e2e/                 # E2E Tests
├── migrations/              # Alembic Migrations
├── run.sh                   # ✅ Start script
├── stop.sh                  # ✅ Stop script
└── test-api.sh             # ✅ API test script
```

## 🧪 Tests

### Run All Domain Tests
```bash
uv run pytest tests/unit/domain/ -v
```

### Run with Coverage
```bash
uv run pytest --cov=app --cov-report=html -v
```

## 📊 Business Logic

### Order Calculation
```
Subtotal    = Sum of all (item.unit_price * item.quantity)
Tax         = Subtotal * 10% (VAT)
Shipping    = 30,000 VND (FREE if Subtotal >= 500,000 VND)
Discount    = 0 (placeholder for future)
────────────────────────────────────────────────────────────
Total       = Subtotal + Tax + Shipping - Discount
```

### Example Calculation
```
Item 1: 100,000 VND × 2 = 200,000 VND
Item 2: 150,000 VND × 1 = 150,000 VND
────────────────────────────────────────
Subtotal:    350,000 VND
Tax (10%):    35,000 VND
Shipping:     30,000 VND  (< 500k)
────────────────────────────────────────
Total:       415,000 VND
```

### Free Shipping Example
```
Item 1: 300,000 VND × 2 = 600,000 VND
────────────────────────────────────────
Subtotal:    600,000 VND
Tax (10%):    60,000 VND
Shipping:          0 VND  (✅ FREE >= 500k)
────────────────────────────────────────
Total:       660,000 VND
```

## 🔄 Order Status Flow

```
pending → confirmed → processing → shipping → delivered
  ↓          ↓           ↓           ↓
cancelled  cancelled  cancelled  cancelled
```

## 🗄️ Database

### Tables
- `orders` - Order master data
- `order_items` - Order line items

### Run Migrations
```bash
uv run alembic upgrade head
```

## 📦 Dependencies

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL 15+
- httpx (for service communication)
- pika (RabbitMQ client)
- Alembic
- pytest, pytest-asyncio

## 🔧 Environment Variables

```bash
DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/order_db"
REDIS_URL="redis://localhost:6379/2"
RABBITMQ_URL="amqp://guest:guest@localhost:5672/"
PRODUCT_SERVICE_URL="http://localhost:8002"
USER_SERVICE_URL="http://localhost:8001"
```

## 📋 Logs

Logs được lưu tại: `../../logs/order-service.log`

```bash
# View logs
tail -f ../../logs/order-service.log
```

## 🏗️ Architecture

Order Service sử dụng **Domain-Driven Design (DDD)**:

### 1. Domain Layer
- **Aggregate Root**: Order
- **Entities**: OrderItem
- **Value Objects**: Money, Address, OrderStatus
- **Domain Events**: OrderCreated, OrderConfirmed, OrderCancelled
- **Business Rules**: Tax (10%), Free shipping (>= 500k), Status transitions

### 2. Application Layer
- **Use Cases**: CreateOrder, UpdateOrderStatus, CancelOrder
- Orchestrates domain logic + external services

### 3. Infrastructure Layer
- **ORM Models**: OrderModel, OrderItemModel
- **Repositories**: OrderRepositoryImpl
- **External Clients**: ProductServiceClient, UserServiceClient
- **Messaging**: RabbitMQ Publisher

### 4. API Layer
- **FastAPI Endpoints**: Orders
- Request/Response DTOs
- Error handling

## 🎯 Business Rules

- Order number format: ORD-YYYYMMDD-XXX
- Tax rate: 10% VAT
- Free shipping threshold: 500,000 VND
- Shipping fee: 30,000 VND
- Multi-vendor support (1 order, multiple vendors)
- Price snapshot (giá lưu tại thời điểm đặt hàng)
- Status transitions must follow rules

## 📊 Test Coverage

```
Domain Layer Tests: 33 tests ✅
- Address VO: 10 tests
- OrderStatus VO: 11 tests  
- Order Entity: 14 tests

Coverage: 64% (Domain logic focused)
```

## 👨‍💻 Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest -v

# Check coverage
uv run pytest --cov=app --cov-report=term-missing

# Start service
bash run.sh

# Stop service
bash stop.sh
```

## 🎊 Summary

Order Service implements:
- ✅ Complex order calculation logic
- ✅ Multi-vendor order support
- ✅ Status transition validation
- ✅ Domain events
- ✅ Ready for integration with Product & User services
- ✅ Logging to `logs/` folder
- ✅ run.sh/stop.sh scripts

---

**Service Running:**
- 🌐 API: http://localhost:8003
- 📚 Docs: http://localhost:8003/docs
- ❤️ Health: http://localhost:8003/health
- 📊 Metrics: http://localhost:8003/metrics

**Logs:**
- 📝 `../../logs/order-service.log`
- 🔢 `../../logs/order-service.pid`


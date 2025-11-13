# 🛍️ Product Service

E-commerce Product Management Service với DDD Architecture.

## 📋 Features

- ✅ Product CRUD (Create, Read, Update, Delete)
- ✅ Category Management
- ✅ Inventory Management
- ✅ Multi-image support (up to 10 images per product)
- ✅ SKU validation và uniqueness
- ✅ Price management (price, compare_price, discount_percent)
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
| API Docs | http://localhost:8002/docs |
| ReDoc | http://localhost:8002/redoc |
| Health Check | http://localhost:8002/health |

## 📂 Project Structure

```
product-service/
├── app/
│   ├── domain/              # Domain Layer (Entities, VOs, Events)
│   │   ├── entities/        # Product, Category
│   │   ├── value_objects/   # Money, SKU, Inventory, Dimensions
│   │   ├── events/          # ProductCreated, ProductUpdated
│   │   ├── exceptions/      # ProductExceptions
│   │   └── repositories/    # Repository Interfaces
│   ├── application/         # Application Layer (Use Cases)
│   │   └── use_cases/       # CreateProduct, GetProduct, UpdateProduct
│   ├── infrastructure/      # Infrastructure Layer
│   │   └── persistence/     # Database, Models, Repositories
│   └── api/                 # API Layer
│       └── v1/              # FastAPI Endpoints
├── tests/
│   ├── unit/                # Unit Tests (64 tests)
│   ├── integration/         # Integration Tests
│   └── e2e/                 # E2E Tests
├── migrations/              # Alembic Migrations
├── run.sh                   # Start script
├── stop.sh                  # Stop script
└── test-api.sh             # API test script
```

## 🧪 Tests

### Run All Tests
```bash
uv run pytest -v
```

### Run Domain Tests
```bash
uv run pytest tests/unit/domain/ -v
```

### Run with Coverage
```bash
uv run pytest --cov=app --cov-report=html -v
```

## 📊 Test Coverage

```
Domain Layer: 75% coverage (418 statements)
- Money VO: 19 tests ✅
- SKU VO: 12 tests ✅
- Inventory VO: 12 tests ✅
- Dimensions VO: 7 tests ✅
- Category Entity: 6 tests ✅
- Product Entity: 12 tests ✅
```

## 🗄️ Database

### Run Migrations
```bash
uv run alembic upgrade head
```

### Create Migration
```bash
uv run alembic revision --autogenerate -m "description"
```

### Rollback
```bash
uv run alembic downgrade -1
```

## 📝 API Examples

### Create Product
```bash
curl -X POST "http://localhost:8002/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{
    "vendor_id": "uuid-here",
    "category_id": "uuid-here",
    "name": "Áo thun cotton",
    "description": "Áo thun 100% cotton",
    "price": "150000",
    "sku": "SHIRT-001",
    "quantity": 100
  }'
```

### Get Product
```bash
curl "http://localhost:8002/api/v1/products/{product_id}"
```

## 📦 Dependencies

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL 15+
- Alembic
- pytest, pytest-asyncio

## 🔧 Environment Variables

```bash
DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/product_db"
REDIS_URL="redis://localhost:6379/1"
MINIO_ENDPOINT="localhost:9000"
ENVIRONMENT="development"
LOG_LEVEL="INFO"
```

## 📋 Logs

Logs được lưu tại: `../../logs/product-service.log`

```bash
# View logs
tail -f ../../logs/product-service.log
```

## 🏗️ Architecture

Product Service sử dụng **Domain-Driven Design (DDD)**:

### 1. Domain Layer
- **Entities**: Product (Aggregate Root), Category
- **Value Objects**: Money, SKU, Inventory, Dimensions
- **Domain Events**: ProductCreated, ProductUpdated, ProductOutOfStock
- **Domain Exceptions**: ProductNotFoundException, DuplicateSKUException

### 2. Application Layer
- **Use Cases**: CreateProduct, UpdateProduct, GetProduct
- Business logic orchestration

### 3. Infrastructure Layer
- **ORM Models**: ProductModel, CategoryModel, ProductImageModel
- **Repositories**: ProductRepositoryImpl, CategoryRepositoryImpl
- Database connection và persistence

### 4. API Layer
- **FastAPI Endpoints**: Products, Categories
- Request/Response DTOs
- Error handling

## 🎯 Business Rules

- SKU must be unique across all products
- Price must be > 0
- Compare price must be >= actual price
- Max 10 images per product
- Inventory quantity must be >= 0
- Slug auto-generated from product name

## 👨‍💻 Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest -v

# Check coverage
uv run pytest --cov=app --cov-report=term-missing

# Format code
uv run black app/

# Lint
uv run ruff check app/
```

## 📖 Documentation

- [API Documentation](http://localhost:8002/docs)
- [Domain Model](_md/docs/03-domain-model.md)
- [Implementation Checklist](_md/docs/12-implementation-checklist.md)


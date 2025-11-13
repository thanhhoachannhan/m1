# 👤 User Service

User Service cho E-commerce Multi-Vendor Platform - Xử lý authentication, authorization và user management.

## 🎯 Features

- ✅ **User Registration** (Customer, Vendor, Admin)
- ✅ **Authentication** (JWT tokens - access + refresh)
- ✅ **Password Security** (bcrypt hashing, strength validation)
- ✅ **Profile Management** (Update user info)
- ✅ **Role-Based Access Control** (Customer, Vendor, Admin)
- ✅ **Domain-Driven Design** (4-layer architecture)

## 🏗️ Architecture

```
API Layer (FastAPI)
    ↓
Application Layer (Use Cases)
    ↓
Domain Layer (Entities, Value Objects)
    ↓
Infrastructure Layer (Database, Repositories)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL running (user_db database)
- uv installed (`pip install uv`)

### Setup

```bash
# Install dependencies
uv sync --dev

# Run migrations
uv run alembic upgrade head

# Start service
bash run.sh
```

**Service will start on:** http://localhost:8001

## 📖 API Documentation

Once running, visit:

- **Swagger UI:** http://localhost:8001/docs
- **ReDoc:** http://localhost:8001/redoc
- **OpenAPI JSON:** http://localhost:8001/openapi.json

## 🔌 API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login (returns JWT tokens) |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/logout` | Logout user |

### Users

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/users/me` | Get current user profile | ✅ Required |
| PUT | `/api/v1/users/me` | Update profile | ✅ Required |
| GET | `/api/v1/users/{id}` | Get user by ID | ✅ Admin only |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |

## 🧪 Testing

```bash
# All tests
uv run pytest -v

# Unit tests only (Domain + Application)
uv run pytest tests/unit/ -v

# Integration tests (Database)
uv run pytest tests/integration/ -v

# E2E tests (API)
uv run pytest tests/e2e/ -v

# With coverage
uv run pytest --cov=app --cov-report=html
```

**Test Statistics:**
- Total: 108 tests
- Unit (Domain): 55 tests
- Unit (Application): 22 tests
- Integration: 15 tests
- E2E: 16 tests
- Coverage: 85%

## 📋 Scripts

### Start Service

```bash
bash run.sh
```

Starts service in background with:
- Database migrations auto-applied
- Logging to `../../logs/user-service.log`
- PID saved to `../../logs/user-service.pid`

### Stop Service

```bash
bash stop.sh
```

Gracefully stops the service.

### Test API

```bash
bash test-api.sh
```

Runs manual API tests for all endpoints.

### View Logs

```bash
tail -f ../../logs/user-service.log
```

## 📦 Project Structure

```
user-service/
├── app/
│   ├── domain/              # Domain Layer (entities, VOs, repositories)
│   ├── application/         # Application Layer (use cases)
│   ├── infrastructure/      # Infrastructure Layer (database, repos impl)
│   ├── api/                 # API Layer (FastAPI routers)
│   ├── config.py            # Settings
│   └── main.py              # FastAPI app
├── tests/
│   ├── unit/                # Unit tests (domain + application)
│   ├── integration/         # Integration tests (database)
│   └── e2e/                 # E2E tests (API endpoints)
├── migrations/              # Alembic migrations
├── pyproject.toml           # Dependencies
├── alembic.ini              # Alembic config
├── run.sh                   # Start script
├── stop.sh                  # Stop script
└── test-api.sh              # API testing script
```

## 🗄️ Database

### Tables

- **users** - User accounts (customer, vendor, admin)
- **vendor_profiles** - Additional vendor information

### Migrations

```bash
# Create migration
uv run alembic revision --autogenerate -m "Description"

# Apply migrations
uv run alembic upgrade head

# Rollback
uv run alembic downgrade -1
```

## 🔐 Authentication

### JWT Tokens

**Access Token:**
- Expires: 30 minutes
- Payload: user_id, username, email, role

**Refresh Token:**
- Expires: 7 days
- Payload: user_id

### Example

```bash
# Register
curl -X POST http://localhost:8001/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "SecurePass123",
    "first_name": "John",
    "last_name": "Doe"
  }'

# Login
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "SecurePass123"
  }'

# Use token
curl http://localhost:8001/api/v1/users/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🎯 Business Rules

### Email
- Valid format (regex validation)
- Unique (case-insensitive)
- Normalized to lowercase

### Username
- 3-100 characters
- Unique (case-insensitive)
- Normalized to lowercase

### Password
- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 lowercase letter
- At least 1 digit
- Hashed with bcrypt (salt rounds = 12)

## 🔧 Configuration

Environment variables (via `.env` or environment):

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/user_db
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
```

## 📊 Monitoring

### Logs

```bash
# Real-time logs
tail -f ../../logs/user-service.log

# Search logs
grep "ERROR" ../../logs/user-service.log
```

### Metrics

Prometheus metrics available at: http://localhost:8001/metrics

### Health Check

```bash
curl http://localhost:8001/health
```

## 🐛 Troubleshooting

### Service won't start

```bash
# Check logs
tail -f ../../logs/user-service.log

# Check if port is in use
netstat -ano | findstr :8001

# Check database connection
docker compose ps postgres
```

### Tests failing

```bash
# Ensure database is running
docker compose up -d postgres

# Run migrations
uv run alembic upgrade head

# Run tests
uv run pytest -v
```

## ✅ Verification Checklist

Before deploying:

- [ ] All 108 tests passing
- [ ] Database migrations applied
- [ ] Service starts without errors
- [ ] Health check returns 200
- [ ] Can register user
- [ ] Can login and get token
- [ ] Protected endpoints require auth
- [ ] Logs are being written

## 📚 Documentation

See main project documentation in `_md/docs/`:

- [Business Logic](_md/docs/02-business-logic.md)
- [DDD Architecture](_md/docs/07-ddd-architecture.md)
- [API Specification](_md/docs/06-api-specification.md)

## 🎉 Status

**User Service: ✅ Complete and Production-Ready!**

- 108/108 tests passing
- 85% code coverage
- DDD architecture implemented
- All CRUD operations working
- JWT authentication working
- Database migrations applied

---

**Built with ❤️ using Domain-Driven Design**


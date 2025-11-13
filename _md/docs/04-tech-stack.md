# 🧱 Tech Stack Chi Tiết

> **Mục đích:** Liệt kê đầy đủ công nghệ, versions, và cấu hình cho từng component.

---

## 🎨 Frontend Stack

### Core Framework
- **Next.js** 14.2.0+
  - App Router (mới nhất)
  - Server Components
  - Server-Side Rendering (SSR)
  - Static Site Generation (SSG)

### Language
- **TypeScript** 5.4.0+
  - Strict mode enabled
  - Path aliases: `@/*`

### UI Library & Styling
- **Shadcn/UI** 
  - Radix UI primitives
  - Accessible components
  - Customizable với Tailwind

- **Tailwind CSS** 3.4.0+
  - JIT mode
  - Custom theme config
  - Dark mode support

- **Tailwind Plugins:**
  - `tailwindcss-animate` - Animations
  - `@tailwindcss/typography` - Prose styles
  - `@tailwindcss/forms` - Form styles

### State Management
- **Redux Toolkit** 2.0.0+
  - `createSlice` API
  - `createAsyncThunk` cho async operations
  - RTK Query (optional)

- **React Redux** 9.0.0+
  - Hooks API: `useSelector`, `useDispatch`
  - TypeScript support

- **Redux Persist** 6.0.0+
  - localStorage persistence
  - State hydration

### Form Handling
- **React Hook Form** 7.51.0+
  - Uncontrolled components
  - Better performance
  
- **Zod** 3.22.0+
  - Schema validation
  - TypeScript inference
  - Integration với React Hook Form: `@hookform/resolvers`

### HTTP Client
- **Axios** 1.6.0+
  - Interceptors (request/response)
  - Timeout config
  - Async/await support

### Icons & Assets
- **Lucide React** 0.368.0+
  - Tree-shakeable
  - Customizable size/color

### Utilities
- **date-fns** 3.3.0+ - Date manipulation
- **clsx** + **tailwind-merge** - Class name utilities
- **class-variance-authority** - Variant styles

### Charts (Analytics)
- **Recharts** 2.12.0+ - Data visualization

---

## 🔧 Backend Stack

### Core Framework
- **FastAPI** 0.100.0+
  - Async support
  - Auto OpenAPI docs
  - Pydantic validation

### Language
- **Python** 3.11+
  - Type hints
  - Async/await
  - Dataclasses

### Package Manager
- **uv** - Fast Python package manager
  - Faster than pip
  - Better dependency resolution
  - `pyproject.toml` based

### ASGI Server
- **Uvicorn** 0.23.0+
  - `uvicorn[standard]` - With extra features
  - Auto-reload cho development
  - Multiple workers cho production

### Validation
- **Pydantic** 2.0.0+
  - V2 with better performance
  - `pydantic-settings` - Config management
  - Schema validation
  - JSON serialization

### Database ORM
- **SQLAlchemy** 2.0.0+
  - Async support (`asyncpg`)
  - Declarative models
  - Query builder

- **Alembic** - Database migrations
  - Auto-generate migrations
  - Version control for schema

### Database Driver
- **asyncpg** 0.28.0+ - PostgreSQL async driver
  - Faster than psycopg2
  - Connection pooling

### Authentication
- **PyJWT** 2.8.0+ - JWT tokens
  - HS256 algorithm
  - Token expiration

- **bcrypt** 4.0.0+ - Password hashing
  - Salt rounds: 12
  - Secure hashing

### Messaging
- **pika** 1.3.0+ - RabbitMQ client
  - Topic exchange
  - Durable queues

### Caching
- **redis** 5.0.0+ - Redis Python client
  - Async support
  - Connection pooling

### Object Storage
- **minio** 7.2.0+ - MinIO Python SDK
  - S3-compatible API
  - Async operations

### HTTP Client (Service-to-Service)
- **httpx** 0.24.0+ - Async HTTP client
  - Better than requests
  - Timeout support
  - Retry logic

### Monitoring
- **prometheus-client** 0.17.0+ - Metrics
  - Counter, Gauge, Histogram
  - Custom metrics

### Testing
- **pytest** 7.4.0+ - Test framework
- **pytest-asyncio** 0.21.0+ - Async test support
- **pytest-cov** 4.1.0+ - Coverage reports
- **httpx** - Test client cho FastAPI

### Utilities
- **python-multipart** - File upload support

---

## 🗄️ Infrastructure Stack

### Database
- **PostgreSQL** 15+
  - JSONB support
  - Full-text search
  - Connection pooling

**Configuration:**
```yaml
# docker-compose.yml
postgres:
  image: postgres:15-alpine
  environment:
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: postgres
  volumes:
    - postgres_data:/var/lib/postgresql/data
  ports:
    - "5432:5432"
```

### Cache
- **Redis** 7+
  - In-memory data store
  - Pub/Sub support
  - TTL support

**Configuration:**
```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
```

### Message Queue
- **RabbitMQ** 3.12+
  - Management plugin enabled
  - Topic exchange
  - Message persistence

**Configuration:**
```yaml
rabbitmq:
  image: rabbitmq:3.12-management-alpine
  environment:
    RABBITMQ_DEFAULT_USER: guest
    RABBITMQ_DEFAULT_PASS: guest
  ports:
    - "5672:5672"   # AMQP
    - "15672:15672" # Management UI
```

### Object Storage
- **MinIO** Latest
  - S3-compatible
  - Bucket management
  - Public/private access

**Configuration:**
```yaml
minio:
  image: minio/minio:latest
  command: server /data --console-address ":9001"
  environment:
    MINIO_ROOT_USER: minioadmin
    MINIO_ROOT_PASSWORD: minioadmin
  ports:
    - "9000:9000"   # API
    - "9001:9001"   # Console
  volumes:
    - minio_data:/data
```

### Reverse Proxy
- **Nginx** Latest (Alpine)
  - HTTP/2 support
  - Gzip compression
  - Rate limiting

**Configuration:**
```nginx
worker_processes auto;
events {
    worker_connections 1024;
}
http {
    gzip on;
    gzip_types application/json;
    
    limit_req_zone $binary_remote_addr zone=general:10m rate=100r/s;
    limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/m;
}
```

### Monitoring
- **Prometheus** 2.45+
  - Metrics collection
  - PromQL queries
  - Alerting

- **Grafana** 10+
  - Dashboards
  - Visualizations
  - Alerts

**Configuration:**
```yaml
prometheus:
  image: prom/prometheus:latest
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
  ports:
    - "9090:9090"

grafana:
  image: grafana/grafana:latest
  environment:
    GF_SECURITY_ADMIN_USER: admin
    GF_SECURITY_ADMIN_PASSWORD: admin
  ports:
    - "3001:3000"
```

### Containerization
- **Docker** 24+
- **Docker Compose** v2

---

## 📦 Dependencies Management

### Backend (Python)

**pyproject.toml Example:**
```toml
[project]
name = "user-service"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.100.0",
    "uvicorn[standard]>=0.23.0",
    "sqlalchemy>=2.0.0",
    "asyncpg>=0.28.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    "pyjwt>=2.8.0",
    "bcrypt>=4.0.0",
    "redis>=5.0.0",
    "pika>=1.3.0",
    "httpx>=0.24.0",
    "prometheus-client>=0.17.0",
    "python-multipart>=0.0.6",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.1.0",
    "alembic>=1.12.0",
    "ruff>=0.1.0",
    "mypy>=1.5.0",
]
```

**Commands:**
```bash
# Install với uv
uv sync                # Install all deps
uv add package-name    # Add new package
uv remove package-name # Remove package
uv pip list            # List installed packages
```

### Frontend (Node.js)

**package.json Example:**
```json
{
  "name": "ecommerce-web",
  "version": "1.0.0",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "test": "jest"
  },
  "dependencies": {
    "next": "^14.2.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "typescript": "^5.4.0",
    "@radix-ui/react-avatar": "^1.0.4",
    "@radix-ui/react-dialog": "^1.0.5",
    "@radix-ui/react-dropdown-menu": "^2.0.6",
    "@radix-ui/react-label": "^2.0.2",
    "@radix-ui/react-select": "^2.0.0",
    "@radix-ui/react-slot": "^1.0.2",
    "@radix-ui/react-toast": "^1.1.5",
    "class-variance-authority": "^0.7.0",
    "clsx": "^2.1.0",
    "tailwind-merge": "^2.2.0",
    "tailwindcss-animate": "^1.0.7",
    "lucide-react": "^0.368.0",
    "axios": "^1.6.0",
    "@reduxjs/toolkit": "^2.0.0",
    "react-redux": "^9.0.0",
    "redux-persist": "^6.0.0",
    "react-hook-form": "^7.51.0",
    "zod": "^3.22.0",
    "@hookform/resolvers": "^3.3.0",
    "date-fns": "^3.3.0",
    "recharts": "^2.12.0"
  },
  "devDependencies": {
    "@types/node": "^20",
    "@types/react": "^18",
    "@types/react-dom": "^18",
    "autoprefixer": "^10.4.0",
    "postcss": "^8",
    "tailwindcss": "^3.4.0",
    "eslint": "^8",
    "eslint-config-next": "14.2.0"
  }
}
```

**Commands:**
```bash
npm install              # Install all deps
npm install package-name # Add package
npm uninstall package    # Remove package
npm run dev              # Development
npm run build            # Production build
npm test                 # Run tests
```

---

## 🔧 Development Tools

### Code Quality (Backend)

**Linter:**
- **ruff** - Fast Python linter
  ```bash
  uv run ruff check .
  uv run ruff check --fix .
  ```

**Formatter:**
- **black** - Code formatter
  ```bash
  uv run black .
  ```

**Type Checker:**
- **mypy** - Static type checker
  ```bash
  uv run mypy app/
  ```

### Code Quality (Frontend)

**Linter:**
- **ESLint** - JavaScript/TypeScript linter
  ```bash
  npm run lint
  ```

**Formatter:**
- **Prettier** - Code formatter
  ```bash
  npx prettier --write .
  ```

**Type Checker:**
- **TypeScript** - Built-in
  ```bash
  npx tsc --noEmit
  ```

---

## 🌍 Environment Variables

### Backend Service (.env)
```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/user_db

# Redis
REDIS_URL=redis://localhost:6379/0

# RabbitMQ
RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# JWT
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=products
MINIO_SECURE=false

# Environment
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
```

### Frontend (.env.local)
```env
# API Gateway
NEXT_PUBLIC_API_URL=http://localhost/api/v1

# Direct service URLs (optional)
NEXT_PUBLIC_USER_SERVICE_URL=http://localhost:8001/api/v1
NEXT_PUBLIC_PRODUCT_SERVICE_URL=http://localhost:8002/api/v1
NEXT_PUBLIC_ORDER_SERVICE_URL=http://localhost:8003/api/v1

# MinIO
NEXT_PUBLIC_MINIO_URL=http://localhost:9000
```

---

## 🚀 Version Requirements Summary

| Component | Version | Notes |
|-----------|---------|-------|
| **Python** | 3.11+ | Required for all services |
| **Node.js** | 20+ | Required for frontend |
| **PostgreSQL** | 15+ | JSONB support needed |
| **Redis** | 7+ | Latest stable |
| **RabbitMQ** | 3.12+ | With management plugin |
| **MinIO** | Latest | S3-compatible API |
| **Docker** | 24+ | Compose V2 |
| **Nginx** | Latest | Alpine variant |

---

## 📚 Documentation Tools

- **OpenAPI/Swagger** - Auto-generated từ FastAPI
- **Postman** - API testing
- **Draw.io** - Architecture diagrams

---

**Tiếp theo:** Đọc `04-database.md` để hiểu database schema chi tiết.


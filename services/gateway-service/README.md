# 🌐 API Gateway Service

E-commerce API Gateway with JWT Authentication, Circuit Breaker, and Proxy.

## 📋 Features

- ✅ JWT Authentication & Authorization
- ✅ Circuit Breaker pattern (CLOSED/OPEN/HALF_OPEN)
- ✅ Service proxy routing
- ✅ Rate limiting (via Nginx)
- ✅ Health checks
- ✅ Prometheus metrics
- ✅ Request logging
- ✅ Error handling

## 🏗️ 2-Tier Architecture

```
External → Nginx (Layer 1) → Gateway Service (Layer 2) → Backend Services
           ├─ Rate Limiting    ├─ JWT Validation
           ├─ SSL/TLS          ├─ Circuit Breaker  
           └─ Static Files     └─ Proxy Routing
```

## 🚀 Quick Start

### 1. Start Gateway
```bash
bash run.sh
```

### 2. Stop Gateway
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
| API Docs | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |
| Metrics | http://localhost:8000/metrics |

## 🔀 Proxy Routes

| Path | Target Service | Auth Required |
|------|----------------|---------------|
| `/api/v1/auth/*` | User Service (8001) | ❌ Public |
| `/api/v1/products/*` | Product Service (8002) | ❌ Public |
| `/api/v1/orders/*` | Order Service (8003) | ✅ JWT Required |

## 🔐 Authentication

### JWT Token Format
```json
{
  "user_id": "uuid",
  "email": "user@example.com",
  "role": "customer|vendor|admin",
  "exp": 1234567890
}
```

### Using JWT in Requests
```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:8000/api/v1/orders/
```

## 🛡️ Circuit Breaker

### States
- **CLOSED**: Normal operation (all requests go through)
- **OPEN**: Service down (fail fast, no requests)
- **HALF_OPEN**: Testing recovery (limited requests)

### Configuration
```python
failure_threshold = 5      # Failures before opening
recovery_timeout = 60      # Seconds before retry
success_threshold = 2      # Successes to close
```

### Circuit Breakers
- User Service Circuit Breaker
- Product Service Circuit Breaker
- Order Service Circuit Breaker

## 🧪 Tests

### Run All Tests
```bash
uv run pytest tests/ -v
```

**Result:** 13/13 tests ✅ PASSED in 5.02s

### Test Coverage
- Auth Middleware: 5 tests ✅
- Circuit Breaker: 8 tests ✅
- JWT validation: ✅
- Token expiration: ✅
- Role-based access: ✅
- Circuit states: ✅

## 📦 Backend Services

Gateway proxies to:

| Service | URL | Health |
|---------|-----|--------|
| User Service | http://localhost:8001 | /health |
| Product Service | http://localhost:8002 | /health |
| Order Service | http://localhost:8003 | /health |

## 🔧 Configuration

### Environment Variables
```bash
USER_SERVICE_URL="http://localhost:8001"
PRODUCT_SERVICE_URL="http://localhost:8002"
ORDER_SERVICE_URL="http://localhost:8003"
JWT_SECRET_KEY="your-secret-key"
JWT_ALGORITHM="HS256"
REDIS_URL="redis://localhost:6379/3"
```

## 📂 Project Structure

```
gateway-service/
├── app/
│   ├── middleware/
│   │   └── auth.py          # JWT validation, role checking
│   ├── services/
│   │   ├── circuit_breaker.py  # Circuit breaker logic
│   │   └── http_client.py   # HTTP client with retry
│   ├── routes/
│   │   └── proxy.py         # Proxy routes
│   └── main.py              # FastAPI app
├── tests/
│   ├── test_auth_middleware.py   # 5 tests
│   └── test_circuit_breaker.py   # 8 tests
├── run.sh                   # ✅ Start script
├── stop.sh                  # ✅ Stop script
└── test-api.sh             # ✅ Test script
```

## 🌐 Nginx Configuration

### Files
```
infra/docker/nginx/
├── nginx.conf       # Main config
├── default.conf     # Server config
└── Dockerfile       # Nginx image
```

### Rate Limiting
- Auth endpoints: 5 requests/minute
- General API: 100 requests/second
- Upload: 10 requests/minute

## 🎯 Key Features

✅ **JWT Authentication** - Secure API access  
✅ **Role-Based Access** - Admin, Vendor, Customer  
✅ **Circuit Breaker** - Prevent cascading failures  
✅ **Service Discovery** - Dynamic routing  
✅ **Health Checks** - Monitor backend services  
✅ **Metrics** - Prometheus integration  
✅ **Logging** - Structured logging  
✅ **Error Handling** - Graceful degradation  
✅ **Scripts** - run.sh/stop.sh with logging  

## 📝 Logs

Logs được lưu tại: `../../logs/gateway-service.log`

```bash
# View logs
tail -f ../../logs/gateway-service.log
```

## 👨‍💻 Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest -v

# Start service
bash run.sh

# Stop service
bash stop.sh
```

## 🎊 Summary

API Gateway is the **entry point** for all API requests with:
- ✅ 2-tier architecture (Nginx + FastAPI)
- ✅ JWT authentication
- ✅ Circuit breaker for resilience
- ✅ Proxy routing to 3 backend services
- ✅ 13 tests PASSED
- ✅ run.sh/stop.sh scripts
- ✅ Logging to `logs/` folder
- ✅ Production ready

---

**Service Running:**
- 🌐 Gateway: http://localhost:8000
- 📚 Docs: http://localhost:8000/docs
- ❤️ Health: http://localhost:8000/health
- 📊 Metrics: http://localhost:8000/metrics

**Logs:**
- 📝 `../../logs/gateway-service.log`
- 🔢 `../../logs/gateway-service.pid`


# 🌐 API Gateway Implementation - 2-Tier Architecture

> **Mục đích:** Hướng dẫn implement 2-tier API Gateway (Nginx + FastAPI Gateway Service).

---

## 🏗️ 2-Tier Gateway Architecture

```
External Requests
       │
       ▼
┌────────────────────┐
│  Layer 1: Nginx    │ ← Entry point
│  • SSL/TLS         │
│  • Rate Limiting   │
│  • Static Files    │
└─────────┬──────────┘
          │
          ▼
┌────────────────────────────┐
│  Layer 2: Gateway Service  │ ← Logic layer
│  (FastAPI - Port 8000)     │
│  • JWT Validation          │
│  • Authorization (RBAC)    │
│  • Circuit Breaker         │
│  • Routing                 │
│  • API Composition         │
└─────────┬──────────────────┘
          │
          ├────┬────┬────┐
          ▼    ▼    ▼    ▼
        User Product Order ...
```

---

## 🔧 Layer 1: Nginx Configuration

### `infra/docker/nginx/nginx.conf`

```nginx
worker_processes auto;
error_log /var/log/nginx/error.log warn;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    # JSON logging
    log_format json_combined escape=json '{'
        '"time":"$time_iso8601",'
        '"method":"$request_method",'
        '"uri":"$request_uri",'
        '"status":$status,'
        '"duration":$request_time,'
        '"ip":"$remote_addr"'
    '}';
    
    access_log /var/log/nginx/access.log json_combined;
    
    # Performance
    sendfile on;
    tcp_nopush on;
    keepalive_timeout 65;
    
    # Gzip
    gzip on;
    gzip_vary on;
    gzip_types application/json application/javascript text/css;
    
    # Rate limiting zones
    limit_req_zone $binary_remote_addr zone=general:10m rate=100r/s;
    limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/m;
    
    include /etc/nginx/conf.d/*.conf;
}
```

### `infra/docker/nginx/default.conf`

```nginx
upstream api_gateway {
    least_conn;
    server api-gateway:8000 max_fails=3 fail_timeout=30s;
}

upstream frontend {
    server frontend:3000;
}

server {
    listen 80;
    server_name localhost;
    client_max_body_size 10M;
    
    # Frontend (static + SSR)
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    # Auth endpoints (strict rate limit)
    location /api/v1/auth {
        limit_req zone=auth burst=10 nodelay;
        proxy_pass http://api_gateway;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    # Other API endpoints
    location /api/v1/ {
        limit_req zone=general burst=50 nodelay;
        proxy_pass http://api_gateway;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    # Health check
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
}
```

---

## ⚙️ Layer 2: Gateway Service (FastAPI)

### Project Structure

```
infra/gateway/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── middleware/
│   │   ├── auth.py          # JWT validation
│   │   └── logging.py       # Request logging
│   ├── routes/
│   │   ├── proxy.py         # Proxy routes
│   │   └── composition.py   # API composition
│   └── services/
│       ├── http_client.py   # HTTP client với retry
│       └── circuit_breaker.py
├── tests/
├── pyproject.toml
└── run.sh
```

### `app/config.py`

```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    
    # Backend services
    USER_SERVICE_URL: str = "http://user-service:8001"
    PRODUCT_SERVICE_URL: str = "http://product-service:8002"
    ORDER_SERVICE_URL: str = "http://order-service:8003"
    
    # Circuit breaker
    CIRCUIT_BREAKER_THRESHOLD: int = 5
    CIRCUIT_BREAKER_TIMEOUT: int = 30
    
    # Retry
    MAX_RETRIES: int = 3
    RETRY_BACKOFF: float = 1.0
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    class Config:
        env_file = ".env"

settings = Settings()
```

---

### Auth Middleware

**`app/middleware/auth.py`:**
```python
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import jwt
from app.config import settings

PUBLIC_PATHS = [
    "/health",
    "/metrics",
    "/docs",
    "/openapi.json",
    "/api/v1/auth/login",
    "/api/v1/auth/register",
    "/api/v1/products",  # GET only
]

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip auth cho public paths
        if any(request.url.path.startswith(path) for path in PUBLIC_PATHS):
            return await call_next(request)
        
        # Extract token
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid authorization header"
            )
        
        token = auth_header.split(" ")[1]
        
        try:
            # Validate JWT
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            
            # Add user context to request
            request.state.user_id = payload.get("sub")
            request.state.user_role = payload.get("role")
            request.state.user_email = payload.get("email")
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return await call_next(request)

def require_role(*allowed_roles: str):
    """Decorator để check user role"""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            user_role = getattr(request.state, "user_role", None)
            if user_role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Requires role: {', '.join(allowed_roles)}"
                )
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator
```

---

### Circuit Breaker

**`app/services/circuit_breaker.py`:**
```python
from enum import Enum
from datetime import datetime, timedelta
from typing import Dict

class CircuitState(Enum):
    CLOSED = "closed"      # Normal
    OPEN = "open"          # Failing
    HALF_OPEN = "half_open"  # Testing

class CircuitBreaker:
    def __init__(self, threshold: int = 5, timeout: int = 30):
        self.threshold = threshold
        self.timeout = timeout
        self.circuits: Dict[str, dict] = {}
    
    def can_request(self, service_name: str) -> bool:
        circuit = self._get_circuit(service_name)
        
        if circuit["state"] == CircuitState.CLOSED:
            return True
        
        if circuit["state"] == CircuitState.OPEN:
            # Check timeout
            if datetime.now() - circuit["opened_at"] > timedelta(seconds=self.timeout):
                circuit["state"] = CircuitState.HALF_OPEN
                return True
            return False
        
        if circuit["state"] == CircuitState.HALF_OPEN:
            return True
        
        return False
    
    def record_success(self, service_name: str):
        circuit = self._get_circuit(service_name)
        circuit["failure_count"] = 0
        circuit["state"] = CircuitState.CLOSED
    
    def record_failure(self, service_name: str):
        circuit = self._get_circuit(service_name)
        circuit["failure_count"] += 1
        
        if circuit["failure_count"] >= self.threshold:
            circuit["state"] = CircuitState.OPEN
            circuit["opened_at"] = datetime.now()
    
    def _get_circuit(self, service_name: str) -> dict:
        if service_name not in self.circuits:
            self.circuits[service_name] = {
                "state": CircuitState.CLOSED,
                "failure_count": 0,
                "opened_at": None,
            }
        return self.circuits[service_name]

# Global instance
circuit_breaker = CircuitBreaker(threshold=5, timeout=30)
```

---

### HTTP Client với Retry

**`app/services/http_client.py`:**
```python
import httpx
import asyncio
from app.config import settings
from app.services.circuit_breaker import circuit_breaker

class ServiceClient:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
        self.max_retries = settings.MAX_RETRIES
        self.backoff = settings.RETRY_BACKOFF
    
    async def request(
        self,
        method: str,
        service_name: str,
        service_url: str,
        path: str,
        **kwargs
    ):
        # Check circuit breaker
        if not circuit_breaker.can_request(service_name):
            raise Exception(f"Circuit breaker open for {service_name}")
        
        full_url = f"{service_url}{path}"
        
        for attempt in range(self.max_retries):
            try:
                response = await self.client.request(method, full_url, **kwargs)
                circuit_breaker.record_success(service_name)
                return response
            
            except (httpx.TimeoutException, httpx.ConnectError) as e:
                circuit_breaker.record_failure(service_name)
                
                if attempt < self.max_retries - 1:
                    wait_time = self.backoff * (2 ** attempt)  # Exponential backoff
                    await asyncio.sleep(wait_time)
                else:
                    raise Exception(f"Failed after {self.max_retries} attempts: {str(e)}")

service_client = ServiceClient()
```

---

### Proxy Routes

**`app/routes/proxy.py`:**
```python
from fastapi import APIRouter, Request, Response
from app.config import settings
from app.services.http_client import service_client

router = APIRouter()

SERVICE_MAP = {
    "user": settings.USER_SERVICE_URL,
    "product": settings.PRODUCT_SERVICE_URL,
    "order": settings.ORDER_SERVICE_URL,
}

async def proxy_request(service_name: str, path: str, request: Request):
    # Prepare headers
    headers = dict(request.headers)
    headers["X-User-ID"] = str(getattr(request.state, "user_id", ""))
    headers["X-User-Role"] = str(getattr(request.state, "user_role", ""))
    headers["X-User-Email"] = str(getattr(request.state, "user_email", ""))
    
    # Get request body
    body = await request.body()
    
    # Forward request
    service_url = SERVICE_MAP[service_name]
    response = await service_client.request(
        method=request.method,
        service_name=service_name,
        service_url=service_url,
        path=f"/api/v1{path}",
        headers=headers,
        content=body,
        params=dict(request.query_params)
    )
    
    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=dict(response.headers)
    )

@router.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_user_service(path: str, request: Request):
    return await proxy_request("user", f"/users/{path}", request)

@router.api_route("/products/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_product_service(path: str, request: Request):
    return await proxy_request("product", f"/products/{path}", request)

@router.api_route("/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_order_service(path: str, request: Request):
    return await proxy_request("order", f"/orders/{path}", request)
```

---

### API Composition

**`app/routes/composition.py`:**
```python
from fastapi import APIRouter, Request, HTTPException
from app.services.http_client import service_client
from app.config import settings

router = APIRouter()

@router.get("/orders/{order_id}/details")
async def get_order_with_details(order_id: str, request: Request):
    """
    Aggregate order + customer + product details
    """
    try:
        # 1. Get order
        order_response = await service_client.request(
            "GET",
            "order",
            settings.ORDER_SERVICE_URL,
            f"/api/v1/orders/{order_id}",
            headers={"Authorization": request.headers.get("Authorization")}
        )
        order_data = order_response.json()
        
        # 2. Get customer info
        customer_id = order_data["customer_id"]
        customer_response = await service_client.request(
            "GET",
            "user",
            settings.USER_SERVICE_URL,
            f"/api/v1/users/{customer_id}",
            headers={"Authorization": request.headers.get("Authorization")}
        )
        customer_data = customer_response.json()
        
        # 3. Get product details for each item
        items_with_details = []
        for item in order_data["items"]:
            try:
                product_response = await service_client.request(
                    "GET",
                    "product",
                    settings.PRODUCT_SERVICE_URL,
                    f"/api/v1/products/{item['product_id']}"
                )
                product_data = product_response.json()
                
                items_with_details.append({
                    **item,
                    "product_details": product_data
                })
            except Exception:
                # Graceful degradation
                items_with_details.append(item)
        
        # 4. Combine data
        return {
            "order": order_data,
            "customer": customer_data,
            "items": items_with_details
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

### Main App

**`app/main.py`:**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from app.config import settings
from app.middleware.auth import AuthMiddleware
from app.routes import proxy, composition

app = FastAPI(title="API Gateway Service", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(AuthMiddleware)

# Routes
app.include_router(proxy.router, prefix="/api/v1")
app.include_router(composition.router, prefix="/api/v1")

# Health check
@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}

# Metrics
Instrumentator().instrument(app).expose(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## 🔒 Security Features

### Rate Limiting (Nginx)
- General API: 100 requests/second
- Auth endpoints: 5 requests/minute
- Burst: 10-50 requests

### JWT Validation (Gateway Service)
- Signature verification
- Expiration check
- Role extraction

### RBAC (Role-Based Access Control)
```python
@require_role("vendor", "admin")
async def vendor_only_endpoint(request: Request):
    # Only vendors and admins can access
    pass
```

---

**Tiếp theo:** Đọc `09-testing.md` và `10-deployment.md`.


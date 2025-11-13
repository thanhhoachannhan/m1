# 🏗️ Kiến Trúc Hệ Thống

> **Mục đích:** Mô tả chi tiết kiến trúc microservices, communication patterns, và data flow.

---

## 📐 Kiến Trúc Tổng Thể

### Microservices Architecture

Hệ thống sử dụng **Microservices Architecture** với các đặc điểm:

```
✅ Service Independence - Mỗi service deploy độc lập
✅ Database per Service - Mỗi service có database riêng
✅ Event-Driven Communication - RabbitMQ messaging
✅ API Gateway Pattern - 2-tier gateway (Nginx + FastAPI)
✅ Circuit Breaker & Retry - Fault tolerance
```

---

## 🎯 2-Tier API Gateway Architecture

### Layer 1: Nginx (Entry Point)

**Vai trò:**
- ✅ SSL/TLS termination (HTTPS)
- ✅ Rate limiting (DDoS protection)
- ✅ Static file serving
- ✅ Load balancing
- ✅ Gzip compression

**Cấu hình:**
```nginx
# Rate limit zones
limit_req_zone $binary_remote_addr zone=general:10m rate=100r/s;
limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/m;

# Forward to API Gateway Service
location /api/v1/ {
    limit_req zone=general burst=50 nodelay;
    proxy_pass http://api-gateway:8000;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### Layer 2: API Gateway Service (FastAPI)

**Vai trò:**
- ✅ JWT validation & authorization
- ✅ Request routing
- ✅ Circuit breaker
- ✅ API composition
- ✅ Request transformation

**Components:**

1. **AuthMiddleware:**
   ```python
   Validate JWT token
   Extract user context (id, role, email)
   Add to request.state
   Check permissions (RBAC)
   ```

2. **Circuit Breaker:**
   ```
   States: CLOSED → OPEN → HALF_OPEN
   Threshold: 5 failures
   Timeout: 30 seconds
   ```

3. **HTTP Client:**
   ```
   Retry logic: Max 3 attempts
   Exponential backoff: 1s, 2s, 4s
   Timeout: 10s total
   ```

---

## 🔄 Communication Patterns

### 1. Synchronous (REST API)

**Client → Gateway → Services:**
```
Frontend → Nginx → API Gateway Service → Backend Service
                    (JWT check)         (Circuit breaker)
                    (Authorization)     (Retry logic)
```

**Service-to-Service:**
```
Order Service → Product Service (verify product)
Order Service → User Service (verify customer)
```

**Implementation:**
- HTTP/REST với JSON
- Async HTTP client (httpx trong Python)
- Timeout: 10s
- Retry: 3 lần với exponential backoff

### 2. Asynchronous (Event-Driven)

**RabbitMQ Topic Exchange:**
```
Service A → RabbitMQ → Service B
         (publish)   (consume)
         
Exchange: ecommerce.events
Type: topic
Queues: notification.queue, analytics.queue
```

**Events:**
- `user.registered` - User đăng ký thành công
- `product.created` - Sản phẩm mới được tạo
- `order.created` - Đơn hàng mới
- `order.shipped` - Đơn hàng đang giao
- `payment.completed` - Thanh toán thành công

**Event Schema:**
```json
{
  "event_id": "uuid",
  "event_type": "order.created",
  "timestamp": "2024-01-01T00:00:00Z",
  "service": "order-service",
  "data": { /* event-specific data */ }
}
```

---

## 🗄️ Database Strategy

### Database per Service

**user_db:**
- Tables: users, vendor_profiles
- Owner: User Service

**product_db:**
- Tables: products, categories, product_images
- Owner: Product Service

**order_db:**
- Tables: orders, order_items
- Owner: Order Service

### Cross-Service Data Access

**❌ KHÔNG truy cập trực tiếp database của service khác**

**✅ Sử dụng API hoặc Events:**
```
Order Service cần product info:
  → Call Product Service API: GET /products/{id}
  → Hoặc cache product data locally (CQRS pattern)
```

### Data Consistency

**Eventual Consistency:**
- Chấp nhận dữ liệu không sync ngay lập tức
- Sử dụng events để sync data
- Example: Order service cache product data, update khi nhận ProductUpdatedEvent

**Transactional Consistency:**
- Trong cùng 1 service: ACID transactions
- Cross-service: Saga pattern (future) hoặc accept eventual consistency

---

## 🔐 Security Architecture

### Authentication Flow

```
1. User login → User Service
   ↓
2. User Service validates credentials
   ↓
3. Generate JWT tokens:
   - Access token (30 min)
   - Refresh token (7 days)
   ↓
4. Return tokens to client
   ↓
5. Client stores tokens (localStorage)
   ↓
6. Subsequent requests:
   Authorization: Bearer {access_token}
   ↓
7. API Gateway validates token
   ↓
8. Forward to backend with user context:
   X-User-ID: uuid
   X-User-Role: customer
   X-User-Email: user@example.com
```

### Authorization (RBAC)

**Roles:**
- `customer` - Khách hàng
- `vendor` - Người bán
- `admin` - Quản trị viên

**Permission Matrix:**

| Resource       | Customer | Vendor | Admin |
|---------------|----------|--------|-------|
| View products | ✅ | ✅ | ✅ |
| Create product | ❌ | ✅ | ✅ |
| Edit own product | ❌ | ✅ | ✅ |
| Edit any product | ❌ | ❌ | ✅ |
| Create order | ✅ | ❌ | ✅ |
| View own orders | ✅ | ❌ | ✅ |
| View vendor orders | ❌ | ✅ (own) | ✅ (all) |
| Approve vendor | ❌ | ❌ | ✅ |

---

## 📊 Data Flow Examples

### Flow 1: Customer Đặt Hàng

```
1. Frontend → API Gateway
   POST /api/v1/orders
   Authorization: Bearer {token}
   Body: {items, shipping_address}
   ↓
2. API Gateway
   - Validate JWT
   - Extract customer_id, role
   - Forward to Order Service với headers:
     X-User-ID: {customer_id}
     X-User-Role: customer
   ↓
3. Order Service
   a) Verify customer (call User Service nếu cần)
   b) Verify products (call Product Service):
      GET /products/{id} for each item
   c) Check inventory
   d) Calculate totals
   e) BEGIN TRANSACTION
   f) Create order
   g) Update inventory (call Product Service)
   h) COMMIT
   i) Publish OrderCreatedEvent → RabbitMQ
   ↓
4. Notification Service (async)
   - Consume OrderCreatedEvent
   - Send email confirmation to customer
   ↓
5. Return to Frontend
   - Order details
   - Order number
   - Tracking link
```

### Flow 2: Vendor Cập Nhật Sản Phẩm

```
1. Frontend → API Gateway
   PUT /api/v1/products/{id}
   Authorization: Bearer {token}
   Body: {name, price, quantity}
   ↓
2. API Gateway
   - Validate JWT
   - Extract vendor_id
   - Check role = "vendor"
   - Forward to Product Service
   ↓
3. Product Service
   a) Find product by ID
   b) Check product.vendor_id == X-User-ID (từ header)
   c) If not match → Return 403 Forbidden
   d) Update product
   e) Publish ProductUpdatedEvent
   f) Clear cache
   ↓
4. Return to Frontend
   - Updated product details
```

---

## 🚀 Scalability Strategy

### Horizontal Scaling

**Stateless Services:**
- User Service: Multiple instances behind load balancer
- Product Service: Multiple instances
- Order Service: Multiple instances

**Load Balancing:**
```yaml
# docker-compose.yml
user-service:
  deploy:
    replicas: 3
  
nginx:
  upstream user_service:
    server user-service-1:8001
    server user-service-2:8001
    server user-service-3:8001
```

### Caching Strategy

**Redis Caching:**

1. **User Sessions:**
   - Key: `session:{user_id}`
   - TTL: 30 minutes
   - Refresh on activity

2. **Product Catalog:**
   - Key: `products:list:page:{n}`
   - TTL: 5 minutes
   - Invalidate on product update

3. **Product Details:**
   - Key: `products:detail:{product_id}`
   - TTL: 10 minutes

**Cache Invalidation:**
```python
# When product updated
redis.delete(f"products:detail:{product_id}")
redis.delete("products:list:*")  # Clear all list pages
```

---

## 🔧 Infrastructure Components

### PostgreSQL

**Setup:**
- 3 databases: user_db, product_db, order_db
- Connection pooling: SQLAlchemy async engine
- Migrations: Alembic

**Connection String:**
```
postgresql+asyncpg://user:pass@postgres:5432/user_db
```

### Redis

**Setup:**
- Single instance (cluster nếu cần HA)
- Database separation: 0 (user), 1 (product), 2 (order)

**Usage:**
- Session storage
- Cache
- Rate limiting

### RabbitMQ

**Setup:**
- Topic exchange: `ecommerce.events`
- Durable queues
- Message persistence

**Queues:**
- `notification.queue` - Email notifications
- `analytics.queue` - Business analytics (future)

### MinIO

**Setup:**
- S3-compatible object storage
- Buckets: `products`, `avatars`, `documents`

**Usage:**
- Product images
- User avatars
- Vendor documents

---

## 📈 Monitoring & Observability

### Prometheus Metrics

**Metrics Collection:**
- HTTP request count by endpoint, method, status
- Request duration histogram
- Active requests gauge
- Database connection pool size
- RabbitMQ message rate

### Grafana Dashboards

**Service Health Dashboard:**
- Request rate (req/sec)
- Error rate (%)
- Response time (p50, p95, p99)
- Service uptime

**Business Metrics Dashboard:**
- Orders per hour
- Revenue per day
- Product views
- User registrations
- Conversion rate

### Centralized Logging

**Log Format (JSON):**
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "level": "INFO",
  "service": "order-service",
  "request_id": "uuid",
  "message": "Order created",
  "order_id": "uuid",
  "customer_id": "uuid",
  "total": 1000000
}
```

**Log Aggregation:**
- Development: stdout (JSON)
- Production: Grafana Loki

---

## 🎯 Patterns Summary

| Pattern | Sử Dụng | Lợi Ích |
|---------|---------|---------|
| Microservices | Architecture | Independence, scalability |
| API Gateway | Entry point | Centralized auth, routing |
| Circuit Breaker | Fault tolerance | Fail fast, prevent cascade |
| Event-Driven | Async communication | Loose coupling, scalability |
| Repository | Data access | Testability, flexibility |
| DDD | Domain logic | Rich model, clear boundaries |

---

**Tiếp theo:** Đọc `03-tech-stack.md` để hiểu chi tiết công nghệ sử dụng.


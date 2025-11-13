# 📖 Tổng Quan Hệ Thống E-commerce Multi-Vendor

> **Mục đích:** File này giới thiệu tổng quan về hệ thống, giúp AI Agent hiểu big picture trước khi đi vào chi tiết.

---

## 🎯 Hệ Thống Này Là Gì?

**E-commerce Multi-Vendor Platform** - Nền tảng thương mại điện tử đa người bán, tương tự như **Shopee**, **Lazada**, **Etsy**.

### Đặc Điểm Chính

- **Nhiều vendor** (người bán) có thể đăng ký, tạo shop, bán sản phẩm
- **Khách hàng** mua hàng từ nhiều vendor khác nhau trong cùng 1 đơn hàng
- **Admin** quản lý toàn bộ hệ thống, duyệt vendor, quản lý categories
- **Kiến trúc Microservices** - Các service độc lập, giao tiếp qua API và Events

---

## 🏗️ Kiến Trúc Tổng Quan

```
┌─────────────────────────────────────────────────────────┐
│                     USERS/BROWSERS                       │
│           (Khách hàng, Vendor, Admin)                    │
└────────────────────────┬────────────────────────────────┘
                         │ HTTPS
                         ▼
┌─────────────────────────────────────────────────────────┐
│                 NGINX (Layer 1 Gateway)                  │
│         • SSL/TLS                                        │
│         • Rate Limiting                                  │
│         • Static Files                                   │
└────────────────────────┬────────────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
          ▼                             ▼
┌──────────────────┐      ┌──────────────────────────────┐
│   Frontend       │      │  API Gateway Service         │
│   (Next.js)      │      │  (FastAPI - Layer 2)         │
│   Port: 3000     │      │  • JWT Validation            │
└──────────────────┘      │  • Authorization             │
                          │  • Circuit Breaker           │
                          │  • Routing                   │
                          └──────────┬───────────────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    ▼                ▼                ▼
         ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
         │ User Service │  │Product Service│  │Order Service │
         │   :8001      │  │    :8002      │  │   :8003      │
         └──────┬───────┘  └──────┬────────┘  └──────┬───────┘
                │                 │                   │
                └─────────────────┴───────────────────┘
                                  │
                                  ▼
                    ┌──────────────────────────┐
                    │  Notification Service    │
                    │       :8004              │
                    └──────────┬───────────────┘
                               │
                               ▼
                    ┌──────────────────────────┐
                    │      RabbitMQ            │
                    │  (Event Bus)             │
                    └──────────────────────────┘
```

---

## 🎭 Vai Trò Người Dùng

### 1. Khách Hàng (Customer) 🛒
- Đăng ký, đăng nhập
- Xem sản phẩm, tìm kiếm, lọc
- Thêm vào giỏ hàng
- Đặt hàng (có thể từ nhiều vendor)
- Theo dõi đơn hàng

### 2. Người Bán (Vendor) 🏪
- Đăng ký shop (cần admin duyệt)
- Quản lý sản phẩm (CRUD)
- Upload ảnh sản phẩm
- Xem đơn hàng có sản phẩm của mình
- Cập nhật trạng thái đơn hàng
- Quản lý kho hàng

### 3. Quản Trị Viên (Admin) 👨‍💼
- Duyệt vendor mới đăng ký
- Quản lý categories
- Xem tất cả users, products, orders
- Thống kê toàn hệ thống

---

## 🧩 Các Service Trong Hệ Thống

### Backend Services (Microservices)

1. **User Service** (Port 8001)
   - Authentication (đăng ký, đăng nhập, JWT)
   - User management (customer, vendor, admin)
   - Vendor profile management

2. **Product Service** (Port 8002)
   - Product CRUD
   - Category management
   - Image upload (MinIO)
   - Search & filter products

3. **Order Service** (Port 8003)
   - Tạo đơn hàng
   - Quản lý trạng thái đơn hàng
   - Multi-vendor order splitting
   - Tính toán tổng tiền (subtotal, tax, shipping)

4. **Notification Service** (Port 8004)
   - Nhận events từ RabbitMQ
   - Gửi email notification
   - Templates cho các loại email

### Frontend

- **Next.js 14** (App Router)
- **Shadcn/UI** + **Tailwind CSS**
- **Redux Toolkit** (state management)
- 3 giao diện: Shop (customer), Dashboard (vendor), Admin Panel

### Infrastructure

- **PostgreSQL** - Database cho mỗi service
- **Redis** - Cache & session
- **RabbitMQ** - Event-driven messaging
- **MinIO** - Object storage (images)
- **Nginx** - Reverse proxy & API Gateway Layer 1
- **Prometheus + Grafana** - Monitoring

---

## 🔄 Luồng Hoạt Động Cơ Bản

### Flow 1: Khách Hàng Mua Hàng

```
1. Customer đăng ký/đăng nhập
   ↓
2. Xem sản phẩm (từ nhiều vendor)
   ↓
3. Thêm vào giỏ hàng (Redux state)
   ↓
4. Checkout → Tạo đơn hàng
   ↓
5. Order Service:
   - Verify sản phẩm (gọi Product Service)
   - Tính tổng tiền
   - Tạo order
   - Giảm inventory
   - Publish OrderCreated event
   ↓
6. Notification Service:
   - Nhận event
   - Gửi email xác nhận cho customer
```

### Flow 2: Vendor Quản Lý Đơn Hàng

```
1. Vendor đăng nhập
   ↓
2. Xem đơn hàng có sản phẩm của mình
   ↓
3. Xác nhận đơn hàng (PENDING → CONFIRMED)
   ↓
4. Đóng gói (CONFIRMED → PROCESSING)
   ↓
5. Giao hàng (PROCESSING → SHIPPED)
   - Nhập mã vận đơn
   - Publish OrderShipped event
   ↓
6. Notification Service:
   - Gửi email cho customer: "Đơn hàng đang giao"
```

---

## 📚 Tech Stack

### Backend
- **Language:** Python 3.11+
- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2.0
- **Database:** PostgreSQL 15+
- **Cache:** Redis 7+
- **Message Queue:** RabbitMQ 3.12+
- **Object Storage:** MinIO
- **Package Manager:** uv

### Frontend
- **Framework:** Next.js 14+ (App Router)
- **Language:** TypeScript 5+
- **UI Library:** Shadcn/UI (Radix primitives)
- **Styling:** Tailwind CSS 3+
- **State Management:** Redux Toolkit 2+
- **HTTP Client:** Axios
- **Form:** React Hook Form + Zod

### Infrastructure
- **Containerization:** Docker & Docker Compose
- **Reverse Proxy:** Nginx
- **Monitoring:** Prometheus + Grafana
- **Testing:** pytest (Backend), Jest + RTL (Frontend)

---

## 📂 Cấu Trúc Project

```
ecommerce-microservices/
├── _md/                          # Documentation
│   └── docs/                     # Các file spec này
├── apps/
│   └── web/                      # Frontend Next.js
├── services/                     # Backend microservices
│   ├── user-service/
│   ├── product-service/
│   ├── order-service/
│   └── notification-service/
├── infra/
│   ├── gateway/                  # API Gateway Service (FastAPI)
│   ├── docker/                   # Docker configs
│   │   └── nginx/                # Nginx configs
│   └── monitoring/               # Prometheus, Grafana
├── scripts/                      # Setup, deployment scripts
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## 🎯 Patterns & Best Practices

### Backend Patterns
- ✅ **Domain-Driven Design (DDD)** - 4 layers rõ ràng
- ✅ **Microservices Architecture** - Services độc lập
- ✅ **Event-Driven Architecture** - RabbitMQ messaging
- ✅ **Repository Pattern** - Abstract data access
- ✅ **Circuit Breaker & Retry** - Fault tolerance
- ✅ **API Gateway Pattern** - 2-tier (Nginx + FastAPI)

### Frontend Patterns
- ✅ **Component-based Architecture** - React components
- ✅ **State Management** - Redux Toolkit slices
- ✅ **Server-Side Rendering** - Next.js App Router
- ✅ **Type Safety** - TypeScript strict mode
- ✅ **Design System** - Shadcn/UI components

---

## 📖 Cách Đọc Documentation

AI Agent nên đọc theo thứ tự:

1. **00-overview.md** (file này) - Hiểu tổng quan
2. **01-business-logic.md** - Hiểu nghiệp vụ chi tiết
3. **02-architecture.md** - Hiểu kiến trúc hệ thống
4. **06-ddd-architecture.md** - Hiểu DDD patterns
5. **11-implementation-checklist.md** - Follow từng bước

Các file khác tham khảo khi cần:
- **03-tech-stack.md** - Chi tiết tech stack
- **04-database.md** - Database schema
- **05-api-specification.md** - API endpoints
- **07-frontend.md** - Frontend implementation
- **08-gateway.md** - API Gateway
- **09-testing.md** - Testing strategy
- **10-deployment.md** - Deployment guide

---

## ✅ Mục Tiêu Cuối Cùng

Sau khi hoàn thành, hệ thống sẽ có:

✅ **Chức năng đầy đủ:**
- Multi-vendor marketplace hoàn chỉnh
- Authentication & authorization (RBAC)
- Product management với images
- Shopping cart & checkout
- Order management & tracking
- Email notifications
- Admin dashboard

✅ **Production-ready:**
- 2-Tier API Gateway (Nginx + FastAPI)
- Circuit breaker & retry logic
- Monitoring (Prometheus + Grafana)
- Centralized logging
- Rate limiting & security
- Docker containerization
- Complete test coverage

✅ **Developer-friendly:**
- Clear documentation
- Easy local development (Makefile)
- Automated testing
- CI/CD ready

---

**Tiếp theo:** Đọc file `01-business-logic.md` để hiểu chi tiết logic nghiệp vụ của từng chức năng.


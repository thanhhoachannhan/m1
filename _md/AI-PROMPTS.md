# 🤖 AI AGENT PROMPTS - Copy-Paste Từng Phase

> **Mục đích:** File này chứa các prompts để copy-paste, dẫn AI Agent hoàn thành hệ thống từng giai đoạn.

---

## ⚠️ NGUYÊN TẮC BẮT BUỘC (Nhắc Trong MỌI Prompt)

```
┌──────────────────────────────────────────────────────────────┐
│  🎯 NGUYÊN TẮC: Checklist là nguồn chân lý duy nhất!        │
│  Làm theo checklist, không tự ý thay đổi thứ tự!            │
└──────────────────────────────────────────────────────────────┘

WORKFLOW cho MỖI task/item:

1. ĐỌC requirements của item
2. THAM KHẢO file liên quan (DB Schema, API, Business Logic)
3. HIỂU logic flow (Input → Process → Output)
4. GENERATE CODE dựa trên requirements
5. VIẾT TESTS ngay lập tức (KHÔNG BAO GIỜ skip tests!)
6. CHẠY TESTS: pytest hoặc npm test
7. VERIFY: Tất cả tests PASS ✅
8. CHECK OFF item: - [ ] → - [x]
9. BÁO CÁO: "Completed [Item name]"
10. TIẾP TỤC item tiếp theo

⚠️ QUY TẮC QUAN TRỌNG:
  - KHÔNG BAO GIỜ skip items
  - KHÔNG BAO GIỜ skip tests
  - KHÔNG tiếp tục nếu tests fail
  - LUÔN check off completed items
  - LUÔN verify trước khi move on
```

## 📋 Cách Sử Dụng

1. AI Agent không thể làm hết trong 1 lần
2. Chia thành nhiều phases (sessions)
3. Mỗi phase copy-paste 1 prompt (đã bao gồm nhắc nhở NGUYÊN TẮC)
4. AI làm xong → Báo cáo → Tiếp phase sau

---

## 🎯 PHASE 0: Đọc Documentation (Session đầu tiên)

### Prompt Copy-Paste:

```
⚠️ NGUYÊN TẮC BẮT BUỘC - ĐỌC KỸ:
  - LUÔN làm theo checklist trong file @_md/docs/12-implementation-checklist.md
  - KHÔNG BAO GIỜ skip items
  - KHÔNG BAO GIỜ skip tests
  - Workflow: ĐỌC → HIỂU → CODE → TEST → VERIFY → CHECK OFF → BÁO CÁO
  - KHÔNG tiếp tục nếu tests fail
  - LUÔN verify trước khi move on

────────────────────────────────────────

Tôi có hệ thống documentation cho E-commerce Multi-Vendor trong thư mục _md/docs/

Hãy đọc các files theo thứ tự sau và tóm tắt cho tôi biết bạn đã hiểu:

1. @_md/docs/00-index.md - Mục lục (đọc nhanh)
2. @_md/docs/01-overview.md - Tổng quan hệ thống
3. @_md/docs/02-business-logic.md - Logic nghiệp vụ chi tiết (ĐỌC KỸ!)
4. @_md/docs/03-architecture.md - Kiến trúc
5. @_md/docs/07-ddd-architecture.md - DDD patterns

Sau khi đọc xong, hãy:
- Tóm tắt hệ thống này làm gì
- List ra các services chính
- List ra tech stack
- Xác nhận đã hiểu DDD architecture (4 layers)
- Sẵn sàng implement phase tiếp theo
```

**Kết quả mong đợi:** AI tóm tắt và confirm đã hiểu

---

## 🏗️ PHASE 1: Project Setup & Infrastructure

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC (Luôn tuân thủ):
  1. ĐỌC requirements → HIỂU logic → CODE → TEST ngay
  2. KHÔNG skip tests, KHÔNG tiếp tục nếu fail
  3. CHECK OFF items: - [ ] → - [x]
  4. BÁO CÁO sau mỗi task

────────────────────────────────────────

Bây giờ chúng ta bắt đầu implement.

Mở file @_md/docs/12-implementation-checklist.md

Thực hiện STEP 1: Project Setup (đọc kỹ requirements trong checklist)

Tasks:
1. Tạo root directory structure (apps/, services/, infra/, scripts/)
2. Tạo .gitignore
3. Tạo .env.example và .env
4. Tạo docker-compose.yml với:
   - PostgreSQL (init 3 databases: user_db, product_db, order_db)
   - Redis
   - RabbitMQ (với management UI)
   - MinIO (object storage)
   - Prometheus
   - Grafana
5. Tạo init-db.sql
6. Tạo Makefile với commands (install, up, down, test, migrate)

Sau khi tạo xong:
- TEST: Run `docker-compose up -d postgres redis rabbitmq minio`
- VERIFY: Check tất cả services healthy
- BÁO CÁO: List files đã tạo, test results

Tham khảo:
- @_md/docs/04-tech-stack.md (versions, configs)
- @_md/docs/11-deployment.md (docker-compose examples)
```

**Kết quả mong đợi:** Project setup hoàn chỉnh, infrastructure running

---

## 👤 PHASE 2: User Service - Domain Layer

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Workflow: ĐỌC → CODE → TEST → VERIFY → CHECK OFF → BÁO CÁO
  → KHÔNG skip tests!
  → KHÔNG tiếp tục nếu tests fail!

────────────────────────────────────────

Tiếp tục với User Service.

Mở @_md/docs/12-implementation-checklist.md - STEP 2.1: Domain Layer

Thực hiện:
1. Tạo folder structure: services/user-service/app/domain/
2. Implement Value Objects:
   - domain/value_objects/email.py (validation regex)
   - domain/value_objects/password.py (bcrypt hashing, strength check)
   - domain/value_objects/role.py (Enum: customer, vendor, admin)
3. Implement Entity:
   - domain/entities/user.py (User entity với business methods)
4. Implement Repository Interface:
   - domain/repositories/user_repository.py (abstract methods)
5. Domain Events:
   - domain/events/user_events.py (UserRegistered, UserVerified)
6. Domain Exceptions:
   - domain/exceptions/user_exceptions.py

QUAN TRỌNG - Business rules từ @_md/docs/01-business-logic.md:
- Email: Regex validation, unique
- Password: Min 8 chars, uppercase, lowercase, number
- Username: 3-100 chars, unique, lowercase

SAU KHI CODE XONG:
1. Viết tests: tests/unit/domain/
2. RUN: pytest tests/unit/domain/ -v
3. VERIFY: All tests pass
4. BÁO CÁO: Tests results, coverage

Tham khảo:
- @_md/docs/02-business-logic.md (Section 1: User Management)
- @_md/docs/07-ddd-architecture.md (Entity, VO patterns)
```

**Kết quả mong đợi:** Domain layer hoàn chỉnh với tests pass

---

## 🔧 PHASE 3: User Service - Application Layer

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → ĐỌC → CODE → TEST (mock repository!) → VERIFY → BÁO CÁO
  → Use case tests PHẢI pass!

────────────────────────────────────────

Tiếp tục User Service - Application Layer.

Mở @_md/docs/12-implementation-checklist.md - STEP 2.2: Application Layer

Thực hiện:
1. Tạo Use Cases:
   - application/use_cases/register_user.py (Command, Result, UseCase)
   - application/use_cases/authenticate_user.py
   - application/use_cases/update_profile.py

Logic từ @_md/docs/01-business-logic.md:
- RegisterUser: Check uniqueness → Create entity → Save → Publish event
- AuthenticateUser: Find user → Verify password → Generate JWT → Return tokens
- Login rate limiting: 5 attempts/15 minutes (dùng Redis)

SAU KHI CODE:
1. Viết tests: tests/unit/application/use_cases/
2. Mock repository trong tests
3. RUN: pytest tests/unit/application/ -v
4. VERIFY: All tests pass
5. BÁO CÁO: Test results

Tham khảo:
- @_md/docs/02-business-logic.md (Section 1.1, 1.2)
- @_md/docs/07-ddd-architecture.md (Use Case pattern)
```

---

## 🗄️ PHASE 4: User Service - Infrastructure Layer

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → ĐỌC → CODE → TEST (integration tests với real DB!) → VERIFY → BÁO CÁO
  → Repository tests PHẢI pass!

────────────────────────────────────────

Tiếp tục User Service - Infrastructure Layer.

Mở @_md/docs/12-implementation-checklist.md - STEP 2.3: Infrastructure Layer

Thực hiện:
1. Setup Database:
   - infrastructure/persistence/database.py (SQLAlchemy async engine)
   - infrastructure/persistence/models/base.py
2. ORM Models:
   - infrastructure/persistence/models/user_model.py (SQLAlchemy model)
   - infrastructure/persistence/models/vendor_profile_model.py
3. Repository Implementation:
   - infrastructure/persistence/repositories/user_repository_impl.py
   - Implement: save, find_by_id, find_by_email, exists_by_email
   - Mapping: _entity_to_model, _model_to_entity
4. Security:
   - infrastructure/security/jwt_service.py (create_token, decode_token)
   - infrastructure/security/password_hasher.py
5. Messaging:
   - infrastructure/messaging/rabbitmq_publisher.py
6. Cache:
   - infrastructure/cache/redis_cache.py

Database schema từ @_md/docs/05-database.md:
- users table (id, email, username, password_hash, role, is_active, is_verified)
- vendor_profiles table (user_id FK, business_name, tax_id, is_verified)

SAU KHI CODE:
1. Setup Alembic: alembic init migrations
2. Create migration: alembic revision --autogenerate -m "Create users table"
3. Viết integration tests: tests/integration/repositories/
4. RUN: pytest tests/integration/ -v (cần DB running)
5. VERIFY: Repository CRUD works, mapping correct
6. BÁO CÁO: Test results

Tham khảo:
- @_md/docs/05-database.md (SQL schemas)
- @_md/docs/07-ddd-architecture.md (Repository implementation)
```

---

## 🔌 PHASE 5: User Service - API Layer

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → ĐỌC → CODE → TEST (E2E tests!) → VERIFY → BÁO CÁO
  → E2E tests PHẢI pass: POST /register, POST /login, GET /users/me

────────────────────────────────────────

Tiếp tục User Service - API Layer.

Mở @_md/docs/12-implementation-checklist.md - STEP 2.4: API Layer

Thực hiện:
1. API Schemas (Pydantic):
   - api/schemas/auth_schema.py (RegisterRequest, LoginRequest, AuthResponse)
   - api/schemas/user_schema.py (UserResponse, UpdateProfileRequest)
2. API Routes:
   - api/v1/auth.py
     - POST /auth/register
     - POST /auth/login
     - POST /auth/refresh
     - POST /auth/logout
   - api/v1/users.py
     - GET /users/me
     - PUT /users/me
     - GET /users/{id} (admin only)
3. Dependencies:
   - api/dependencies.py (get_db, get_current_user, require_role)
4. Main App:
   - main.py (FastAPI app, routers, middleware, exception handlers)
   - config.py (Settings từ env)

API spec từ @_md/docs/06-api-specification.md

SAU KHI CODE:
1. Viết E2E tests: tests/e2e/test_auth_api.py
2. Test scenarios:
   - POST /register → 201
   - POST /register duplicate email → 409
   - POST /login → 200 with tokens
   - GET /users/me without token → 401
   - GET /users/me with token → 200
3. RUN: pytest tests/e2e/ -v
4. MANUAL TEST:
   - ./run.sh
   - Open http://localhost:8001/docs
   - Test endpoints qua Swagger UI
5. VERIFY: All working
6. BÁO CÁO: Test results, manual test OK

Tham khảo:
- @_md/docs/06-api-specification.md (Request/Response format)
- @_md/docs/02-business-logic.md (Validation rules)
```

---

## 🎯 PHASE 6: User Service - Hoàn Thiện

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → RUN ALL TESTS: pytest -v --cov=app
  → Coverage PHẢI ≥ 80%
  → Manual test PHẢI OK trước khi DONE

────────────────────────────────────────

Hoàn thiện User Service.

Tasks:
1. Create pyproject.toml với dependencies
2. Create Dockerfile
3. Create run.sh script
4. Setup health check endpoint: /health
5. Setup metrics endpoint: /metrics (Prometheus)
6. Create README.md cho service

FINAL TESTING:
1. RUN ALL TESTS: pytest -v --cov=app
2. VERIFY: Coverage ≥ 80%
3. MANUAL TEST:
   - chmod +x run.sh && ./run.sh
   - Service starts on :8001
   - /health returns 200
   - /metrics returns data
   - Test complete auth flow:
     Register → Login → Get user → Update profile
4. BÁO CÁO chi tiết:
   - Total files created
   - Test results (unit, integration, E2E)
   - Coverage percentage
   - Manual test results

User Service DONE ✅
```

---

## 📦 PHASE 7: Product Service

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Follow DDD: Domain → Application → Infrastructure → API
  → MỖI layer: CODE → TEST → VERIFY → Next layer
  → KHÔNG skip tests ở bất kỳ layer nào!

────────────────────────────────────────

Bắt đầu Product Service (tương tự User Service).

Mở @_md/docs/12-implementation-checklist.md - STEP 3

Follow DDD structure:
1. Domain Layer:
   - entities/product.py, category.py
   - value_objects/money.py, sku.py, inventory.py
   - Tests
2. Application Layer:
   - use_cases/create_product.py, update_product.py, upload_image.py
   - Tests với mock repository
3. Infrastructure Layer:
   - models/product_model.py, category_model.py, product_image_model.py
   - repositories/product_repository_impl.py
   - storage/minio_service.py (upload, delete file)
   - Tests integration
4. API Layer:
   - api/v1/products.py, categories.py
   - Multipart form-data cho image upload
   - Tests E2E

Business logic từ @_md/docs/02-business-logic.md Section 3
Database schema từ @_md/docs/05-database.md
API spec từ @_md/docs/06-api-specification.md

SAU MỖI LAYER:
- Write tests
- Run tests
- Verify pass
- Report

Product Service DONE khi:
- All tests pass
- Service running on :8002
- Image upload works
- Coverage ≥ 80%
```

---

## 🛒 PHASE 8: Order Service

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Order Service QUAN TRỌNG - có logic phức tạp nhất
  → TEST KỸ: Order total calculation, multi-vendor, inventory update
  → Coverage ≥ 80%, tests PHẢI pass!

────────────────────────────────────────

Bắt đầu Order Service.

Mở @_md/docs/12-implementation-checklist.md - STEP 4

Follow DDD structure:
1. Domain Layer:
   - entities/order.py (Aggregate root - create, add_item, confirm, ship, cancel)
   - entities/order_item.py
   - value_objects/money.py, address.py, order_status.py
   - Tests (test Order aggregate behavior)
2. Application Layer:
   - use_cases/create_order.py
     Logic: Verify customer → Verify products → Check inventory → Calculate total → Create order → Update inventory → Publish event
   - use_cases/update_order_status.py
   - Tests với mock
3. Infrastructure Layer:
   - models/order_model.py, order_item_model.py
   - repositories/order_repository_impl.py
   - external/product_service_client.py (HTTP client)
   - external/user_service_client.py
   - messaging/rabbitmq_publisher.py
   - Tests integration
4. API Layer:
   - api/v1/orders.py (POST, GET, PATCH)
   - Tests E2E

Business logic từ @_md/docs/02-business-logic.md Section 5:
- Order creation: 11 steps chi tiết
- Total calculation: subtotal + tax(10%) + shipping - discount
- Free shipping: >= 500k VND
- Multi-vendor handling
- Price snapshot
- Status transitions

Database từ @_md/docs/05-database.md (orders, order_items tables)

Order Service DONE khi:
- Create order works (multi-vendor)
- Inventory updated correctly
- OrderCreated event published
- Tests pass, Coverage ≥ 80%
- Service running on :8003
```

---

## 📧 PHASE 9: Notification Service

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → CODE → TEST (mock SMTP) → VERIFY
  → Test RabbitMQ consumer works
  → Manual test: Publish event → Verify email sent

────────────────────────────────────────

Bắt đầu Notification Service (simpler, không cần DDD).

Mở @_md/docs/12-implementation-checklist.md - STEP 5

Thực hiện:
1. RabbitMQ Consumer:
   - events/consumer.py (setup queue, bind routing keys: order.*, payment.*)
   - events/handlers.py:
     - handle_order_created(event) → Send confirmation email
     - handle_order_shipped(event) → Send shipping email
     - handle_payment_completed(event) → Send payment email
2. Email Service:
   - services/email_service.py (SMTP client, send_email, render_template)
3. Email Templates:
   - templates/order_confirmation.html
   - templates/order_shipped.html
   - Template data từ @_md/docs/01-business-logic.md Section 6.1
4. Main:
   - main.py (start consumer, handle events)

SAU KHI CODE:
1. Tests: Mock SMTP, test handlers
2. RUN: pytest -v
3. MANUAL TEST:
   - Start service
   - Publish test event to RabbitMQ
   - Verify email sent (check logs hoặc mailtrap)
4. BÁO CÁO

Notification Service DONE ✅
```

---

## 🌐 PHASE 10: API Gateway (2-Tier)

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Gateway quan trọng - test kỹ JWT validation, routing, circuit breaker
  → TEST: Auth middleware, proxy routes, rate limiting
  → VERIFY end-to-end: Client → Nginx → Gateway → Services

────────────────────────────────────────

Implement API Gateway (2-tier: Nginx + FastAPI Gateway Service).

Mở @_md/docs/12-implementation-checklist.md - STEP 6

PART A: Nginx (Layer 1)
1. Create infra/docker/nginx/nginx.conf
2. Create infra/docker/nginx/default.conf
   - upstream api_gateway (api-gateway:8000)
   - upstream frontend (frontend:3000)
   - location / → frontend
   - location /api/v1/auth → api_gateway (rate limit: 5r/m)
   - location /api/v1/ → api_gateway (rate limit: 100r/s)
3. Create Dockerfile

PART B: Gateway Service (Layer 2 - FastAPI)
1. Create infra/gateway/app/
2. Middleware:
   - middleware/auth.py (JWT validation, extract user context, require_role)
   - middleware/logging.py (correlation ID, request/response logging)
3. Services:
   - services/circuit_breaker.py (CLOSED/OPEN/HALF_OPEN states)
   - services/http_client.py (retry với exponential backoff)
4. Routes:
   - routes/proxy.py (proxy to backend services, forward headers)
   - routes/composition.py (GET /orders/{id}/details - aggregate data)
5. Main:
   - main.py, config.py
   - Health check, metrics

Chi tiết trong @_md/docs/09-gateway.md

SAU KHI CODE:
1. Tests: Unit tests cho middleware, circuit breaker
2. Integration tests: Proxy routing
3. MANUAL TEST:
   - docker-compose up nginx api-gateway
   - Test http://localhost/api/v1/auth/register
   - Verify rate limiting
   - Verify JWT validation
4. BÁO CÁO

API Gateway DONE ✅
```

---

## 🎨 PHASE 11: Frontend - Setup & Redux

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Redux slices: CODE → TEST (slice tests) → VERIFY
  → API client: CODE → TEST interceptors → VERIFY
  → KHÔNG skip component tests!

────────────────────────────────────────

Bắt đầu Frontend.

Mở @_md/docs/12-implementation-checklist.md - STEP 7

PART A: Project Setup
1. npx create-next-app@latest apps/web --typescript --tailwind --app
2. npx shadcn-ui@latest init
3. Install: @reduxjs/toolkit react-redux redux-persist axios react-hook-form zod
4. Install Shadcn components: button, card, input, form, dialog, toast, table

PART B: Redux Store
1. Create store/index.ts (configureStore, typed hooks)
2. Create store/slices/authSlice.ts:
   - State: user, token, refreshToken, isAuthenticated, isLoading
   - Async thunks: login(), fetchCurrentUser(), logout()
   - Reducers: setToken(), clearAuth()
   - Selectors
3. Create store/slices/cartSlice.ts:
   - State: items (CartItem[])
   - Reducers: addItem(), removeItem(), updateQuantity(), clearCart()
   - Selectors: totalPrice, totalItems
4. Setup Redux Persist (auth + cart → localStorage)
5. Create app/providers.tsx

Chi tiết trong @_md/docs/08-frontend.md

SAU KHI CODE:
1. Tests: Redux slice tests
2. Verify Redux DevTools works
3. BÁO CÁO

Frontend Setup DONE ✅
```

---

## 🖼️ PHASE 12: Frontend - Components & Pages

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → MỖI component: CODE → TEST → VERIFY
  → Test user interactions (click, submit, type)
  → Manual test UI flows

────────────────────────────────────────

Implement Frontend Components & Pages.

Tasks:
1. API Client:
   - lib/api/client.ts (Axios với interceptors)
   - lib/api/auth.ts (login, register methods)
   - lib/api/products.ts (getProducts, createProduct)
   - lib/api/orders.ts (createOrder, getOrders)
2. Components:
   - components/auth/login-form.tsx (React Hook Form + Zod)
   - components/auth/register-form.tsx
   - components/products/product-card.tsx
   - components/products/product-list.tsx
   - components/orders/order-card.tsx
   - components/layout/header.tsx, sidebar.tsx
3. Pages:
   - app/(auth)/login/page.tsx
   - app/(auth)/register/page.tsx
   - app/(shop)/page.tsx (homepage)
   - app/(shop)/products/page.tsx (listing)
   - app/(shop)/products/[slug]/page.tsx (detail)
   - app/(shop)/cart/page.tsx
   - app/(shop)/checkout/page.tsx
   - app/(dashboard)/dashboard/page.tsx
   - app/(dashboard)/products/page.tsx (vendor)
   - app/(dashboard)/orders/page.tsx

Examples trong @_md/docs/08-frontend.md

SAU KHI CODE:
1. MANUAL TEST: npm run dev
2. Test flows:
   - Register → Login → JWT stored
   - Browse products
   - Add to cart → Redux updates
   - Checkout → Order created
3. BÁO CÁO

Frontend DONE ✅
```

---

## 🔗 PHASE 13: Full Integration Testing

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → Integration testing QUAN TRỌNG - test TẤT CẢ flows
  → TEST: Customer flow, Vendor flow, Admin flow
  → VERIFY: Services giao tiếp đúng, events flow, emails sent
  → RE-RUN all tests: make test

────────────────────────────────────────

Integration Testing - Test toàn bộ hệ thống.

Mở @_md/docs/12-implementation-checklist.md - STEP 8

Start tất cả services:
1. docker-compose up -d postgres redis rabbitmq minio
2. Terminal 1: cd services/user-service && ./run.sh
3. Terminal 2: cd services/product-service && ./run.sh
4. Terminal 3: cd services/order-service && ./run.sh
5. Terminal 4: cd services/notification-service && ./run.sh
6. Terminal 5: cd infra/gateway && ./run.sh
7. Terminal 6: cd apps/web && npm run dev
8. docker-compose up nginx

TEST FLOWS:
1. Customer Flow:
   - Register customer via UI
   - Login → JWT received
   - Browse products
   - Add to cart (multiple vendors)
   - Checkout → Create order
   - VERIFY:
     - Order saved in DB
     - Inventory decreased
     - OrderCreated event published
     - Email sent
2. Vendor Flow:
   - Register vendor
   - Admin approves (via API/DB)
   - Login as vendor
   - Create product với images
   - VERIFY:
     - Product saved
     - Images in MinIO
     - ProductCreated event published
3. Order Management:
   - Vendor sees order
   - Update status: PENDING → CONFIRMED → SHIPPED
   - VERIFY: Customer receives emails

CROSS-SERVICE:
- Order Service calls Product Service ✅
- Order Service calls User Service ✅
- Events flow qua RabbitMQ ✅
- Notifications sent ✅

MONITORING:
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001
- All /health endpoints OK
- All /metrics endpoints working

BÁO CÁO TỔNG:
- All services running
- All tests pass
- Integration flows work
- Ready for production ✅
```

---

## 📊 PHASE 14: Documentation & Finalization

### Prompt Copy-Paste:

```
⚠️ NHẮC NHỞ NGUYÊN TẮC:
  → FINAL CHECK: RUN ALL TESTS one more time
  → VERIFY: All services start, all endpoints work
  → Documentation complete

────────────────────────────────────────

Hoàn thiện documentation và cleanup.

Tasks:
1. Create README.md cho mỗi service:
   - services/user-service/README.md
   - services/product-service/README.md
   - services/order-service/README.md
   - apps/web/README.md
   - infra/gateway/README.md
2. Create root README.md với:
   - Quick start
   - Architecture overview
   - How to run
   - Tech stack
3. Verify .env.example đầy đủ
4. Verify .gitignore correct

FINAL CHECKS:
- [ ] All services start without errors
- [ ] All tests pass
- [ ] Documentation complete
- [ ] Docker compose works
- [ ] Makefile commands work

BÁO CÁO CUỐI CÙNG:
- Tổng files created
- Tổng test coverage
- Services status
- ✅ HOÀN THÀNH HỆ THỐNG!
```

---

## 📝 Template Báo Cáo (Sau Mỗi Phase)

```
✅ COMPLETED PHASE [N] - [Tên Phase]

Files Created:
- path/to/file1.py
- path/to/file2.py
- ...

Tests:
• Unit: X/X passed ✅
• Integration: Y/Y passed ✅  
• E2E: Z/Z passed ✅
Coverage: XX%

Manual Testing:
✅ Service starts on :[port]
✅ /health returns 200
✅ [Specific feature] works

Status: ✅ READY

Next Phase: [N+1]
```

---

## 🎯 Tóm Tắt Phases

| Phase | Nội Dung | Thời Gian Ước Tính |
|-------|----------|-------------------|
| 0 | Đọc docs | 47 phút |
| 1 | Project setup | 30 phút |
| 2 | User Service - Domain | 1 giờ |
| 3 | User Service - Application | 1 giờ |
| 4 | User Service - Infrastructure | 1.5 giờ |
| 5 | User Service - API | 1 giờ |
| 6 | User Service - Hoàn thiện | 30 phút |
| 7 | Product Service | 3 giờ |
| 8 | Order Service | 3 giờ |
| 9 | Notification Service | 1.5 giờ |
| 10 | API Gateway | 2 giờ |
| 11 | Frontend - Setup & Redux | 2 giờ |
| 12 | Frontend - Components & Pages | 3 giờ |
| 13 | Integration Testing | 2 giờ |
| 14 | Documentation & Finalization | 1 giờ |

**Tổng:** ~20-25 giờ (chia thành ~14 sessions)

---

## 💡 Tips

1. **Mỗi session làm 1-2 phases**
2. **Luôn test sau mỗi phase** trước khi next
3. **Save progress** (commit code)
4. **Báo cáo chi tiết** sau mỗi phase
5. **Reference docs** khi cần (01-business-logic.md, 04-database.md, etc.)

---

**Bắt đầu với PHASE 0!** 🚀


# 📚 INDEX - Documentation Map

E-commerce Multi-Vendor System - Complete Documentation

---

## 📂 Structure (14 Files)

```
_md/
├── AI-PROMPTS.md           ⭐ Copy-paste to guide AI (14 phases)
│
└── docs/
    ├── 00-index.md                      ← This file (INDEX)
    ├── 01-overview.md                   (314 lines)
    ├── 02-business-logic.md        ⭐   (1,535 lines) 
    ├── 03-architecture.md               (457 lines)
    ├── 04-tech-stack.md                 (350 lines)
    ├── 05-database.md                   (380 lines)
    ├── 06-api-specification.md          (520 lines)
    ├── 07-ddd-architecture.md           (549 lines)
    ├── 08-frontend.md                   (420 lines)
    ├── 09-gateway.md                    (340 lines)
    ├── 10-testing.md                    (280 lines)
    ├── 11-deployment.md                 (310 lines) [includes Makefile]
    └── 12-implementation-checklist.md ⭐ (992 lines)
```

**Total:** 14 files, ~6,500 lines

---

## 🎯 Reading Order for AI

### Phase 0: Read Documentation (~47 minutes)

Follow this order:

1. **01-overview.md** (5 min)
   - Hệ thống là gì? (E-commerce multi-vendor như Shopee)
   - Vai trò: Customer, Vendor, Admin
   - Services: User, Product, Order, Notification
   - Tech stack overview

2. **02-business-logic.md** (20 min) ⭐ **MOST IMPORTANT**
   - User Management: Registration, Login, Vendor approval
   - Product Management: Create, Inventory
   - Order Processing: Create order, Status updates
   - Validation rules (email regex, password strength)
   - Business rules (tax 10%, free ship >= 500k)
   - Edge cases (race conditions, rollbacks)

3. **03-architecture.md** (10 min)
   - Microservices architecture
   - 2-tier API Gateway (Nginx + FastAPI)
   - Communication (REST + Events)
   - Database per service

4. **07-ddd-architecture.md** (10 min)
   - DDD 4 layers (Domain, Application, Infrastructure, API)
   - Entity, Value Object, Repository patterns
   - Code examples

### Phase 1-14: Implementation

→ Use **AI-PROMPTS.md** (root folder)
→ Copy-paste từng prompt theo thứ tự
→ AI làm từng phase → Test → Report → Next

---

## 📋 Files by Priority

### 🔴 Must Read (Core - 47 minutes)

| File | Lines | Mô Tả |
|------|-------|-------|
| **01-overview.md** | 314 | System overview, roles, services |
| **02-business-logic.md** ⭐ | 1,535 | Business rules DETAILED |
| **03-architecture.md** | 457 | Microservices, gateway, patterns |
| **07-ddd-architecture.md** | 549 | DDD 4 layers, code examples |
| **12-implementation-checklist.md** ⭐ | 992 | Step-by-step guide |

### 🟢 Reference (Read When Needed)

| File | Lines | Khi Nào Đọc |
|------|-------|-------------|
| **04-tech-stack.md** | 350 | Setup project (versions, dependencies) |
| **05-database.md** | 380 | Implement models (SQL schemas) |
| **06-api-specification.md** | 520 | Implement API (request/response) |
| **08-frontend.md** | 420 | Implement UI (Redux, components) |
| **09-gateway.md** | 340 | Implement gateway (Nginx + FastAPI) |
| **10-testing.md** | 280 | Write tests (strategy, examples) |
| **11-deployment.md** | 310 | Deploy (Docker, CI/CD, Makefile) |

---

## ⭐ Key Files Explained

### 1. AI-PROMPTS.md (Root - 741 lines)

**14 copy-paste prompts để dẫn AI:**

```
Phase 0  → Đọc docs (47 min)
Phase 1  → Setup project (30 min)
Phase 2  → User Domain layer
Phase 3  → User Application layer
Phase 4  → User Infrastructure layer
Phase 5  → User API layer
Phase 6  → User hoàn thiện
Phase 7  → Product Service (3h)
Phase 8  → Order Service (3h)
Phase 9  → Notification Service (1.5h)
Phase 10 → API Gateway (2h)
Phase 11 → Frontend Setup & Redux (2h)
Phase 12 → Frontend Components (3h)
Phase 13 → Integration Testing (2h)
Phase 14 → Finalization (1h)
```

**Mỗi prompt:**
- Task rõ ràng
- Referenced files
- Test requirements
- Verification checklist
- Report template

### 2. 02-business-logic.md (1,535 lines)

**Detailed business logic:**
- **Section 1:** User Management
  - 1.1: Registration (10 steps: validate → hash → create → save → emit)
  - 1.2: Login (rate limiting 5/15min, JWT generation)
- **Section 2:** Vendor Management
  - 2.1: Vendor registration
  - 2.2: Admin approval workflow
- **Section 3:** Product Management
  - 3.1: Create product (validate, upload images, calculate discount)
  - 3.2: Inventory (SELECT...FOR UPDATE, low stock alerts)
- **Section 5:** Order Processing
  - 5.1: Create order (11 steps, multi-vendor, price snapshot)
  - 5.2: Update status (PENDING→CONFIRMED→SHIPPED→DELIVERED)
- **Section 6:** Notifications (events, email templates)
- **Section 7:** Inventory (atomic operations, rollback)
- **Section 8:** Payment (COD workflow)

### 3. 12-implementation-checklist.md (992 lines)

**Step-by-step implementation:**
- Step 1: Project Setup
- Step 2: User Service (DDD)
  - 2.1: Domain (entities, VOs) + code examples
  - 2.2: Application (use cases) + code examples
  - 2.3: Infrastructure (repository) + code examples
  - 2.4: API (endpoints) + code examples
  - 2.5: Tests & verification
- Step 3-5: Product, Order, Notification Services
- Step 6: API Gateway
- Step 7: Frontend
- Step 8: Integration Testing

---

## 🚀 How to Use

### For AI Agent:

**Step 1:** Open `AI-PROMPTS.md` (root folder)

**Step 2:** Copy Phase 0 prompt → Paste to AI

**Step 3:** AI reads docs → Summarizes → Confirms understanding

**Step 4:** Copy Phase 1 prompt → Paste to AI

**Step 5:** AI implements → Tests → Reports

**Step 6:** Repeat Phase 2→14

**Step 7:** ✅ System complete!

---

## 📊 Statistics

- **Total files:** 14
- **Total lines:** ~6,500
- **Language:** Vietnamese + tech keywords (FastAPI, Redux, PostgreSQL...)
- **Structure:** Simple & Clean
- **Phases:** 14 (from setup to completion)

---

## ✨ What Makes This Special

✅ **Clean structure** - Chỉ 14 files cần thiết
✅ **AI-friendly** - Prompts để copy-paste
✅ **Detailed logic** - Business rules, validation, edge cases
✅ **Vietnamese** - Dễ hiểu, tech keywords giữ nguyên
✅ **Modular** - Mỗi file 1 topic
✅ **Complete** - Đủ để build production system

---

**🚀 START:** Open `AI-PROMPTS.md` and copy Phase 0!

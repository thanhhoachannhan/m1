# ✅ Implementation Checklist - Hướng Dẫn Triển Khai Từng Bước

> **Mục đích:** Checklist chi tiết để AI Agent triển khai hệ thống từ đầu đến cuối. Follow ĐÚNG thứ tự, check off từng item khi xong.

---

## 📌 Quy Tắc Quan Trọng

```
┌──────────────────────────────────────────────────────────────┐
│  🎯 NGUYÊN TẮC: Checklist là nguồn chân lý duy nhất!        │
│  Làm theo checklist, không tự ý thay đổi thứ tự!            │
└──────────────────────────────────────────────────────────────┘

WORKFLOW cho mỗi checklist item:

1. ĐỌC requirements của item
2. THAM KHẢO file liên quan (DB Schema, API, DDD patterns)
3. HIỂU logic flow (Input → Process → Output)
4. GENERATE CODE dựa trên requirements
5. VIẾT TESTS ngay lập tức
6. CHẠY TESTS: pytest hoặc npm test
7. VERIFY: Tất cả tests PASS ✅
8. CHECK OFF item: - [ ] → - [x]
9. BÁO CÁO: "Completed Step X.Y - [Item name]"
10. TIẾP TỤC item tiếp theo

⚠️ QUY TẮC QUAN TRỌNG:
  - KHÔNG BAO GIỜ skip items
  - KHÔNG BAO GIỜ skip tests
  - KHÔNG tiếp tục nếu tests fail
  - LUÔN check off completed items
  - LUÔN verify trước khi move on
```

---

## Step 1: Project Setup & Infrastructure

### 1.1 Tạo Cấu Trúc Project

- [ ] Tạo root directory `ecommerce-microservices/`
- [ ] Tạo folders chính:
  ```
  ├── apps/
  ├── services/
  ├── infra/
  ├── scripts/
  ├── docs/
  ├── shared/
  └── _md/
  ```
- [ ] Create `.gitignore`:
  ```
  __pycache__/
  *.pyc
  .env
  .venv/
  venv/
  node_modules/
  .next/
  dist/
  *.log
  .DS_Store
  ```
- [ ] Create `.env.example`:
  ```env
  # Database
  POSTGRES_USER=postgres
  POSTGRES_PASSWORD=postgres
  
  # JWT
  JWT_SECRET_KEY=change-me-in-production
  JWT_ALGORITHM=HS256
  
  # MinIO
  MINIO_ROOT_USER=minioadmin
  MINIO_ROOT_PASSWORD=minioadmin
  
  # Email
  SMTP_HOST=smtp.gmail.com
  SMTP_PORT=587
  SMTP_USER=
  SMTP_PASSWORD=
  ```
- [ ] Copy `.env.example` to `.env`

### 1.2 Tạo Docker Compose Infrastructure

- [ ] Create `docker-compose.yml`:
  ```yaml
  version: '3.8'
  services:
    postgres:
      image: postgres:15-alpine
      environment:
        POSTGRES_USER: postgres
        POSTGRES_PASSWORD: postgres
      ports:
        - "5432:5432"
      volumes:
        - postgres_data:/var/lib/postgresql/data
        - ./init-db.sql:/docker-entrypoint-initdb.d/init-db.sql
      healthcheck:
        test: ["CMD-SHELL", "pg_isready -U postgres"]
        interval: 10s
        timeout: 5s
        retries: 5
    
    redis:
      image: redis:7-alpine
      ports:
        - "6379:6379"
      healthcheck:
        test: ["CMD", "redis-cli", "ping"]
    
    rabbitmq:
      image: rabbitmq:3.12-management-alpine
      environment:
        RABBITMQ_DEFAULT_USER: guest
        RABBITMQ_DEFAULT_PASS: guest
      ports:
        - "5672:5672"
        - "15672:15672"
    
    minio:
      image: minio/minio:latest
      command: server /data --console-address ":9001"
      environment:
        MINIO_ROOT_USER: minioadmin
        MINIO_ROOT_PASSWORD: minioadmin
      ports:
        - "9000:9000"
        - "9001:9001"
      volumes:
        - minio_data:/data
  
  volumes:
    postgres_data:
    minio_data:
  ```

- [ ] Create `init-db.sql`:
  ```sql
  CREATE DATABASE user_db;
  CREATE DATABASE product_db;
  CREATE DATABASE order_db;
  ```

- [ ] **TEST:** Run `docker-compose up -d postgres redis rabbitmq minio`
- [ ] **VERIFY:**
  - PostgreSQL: `psql -h localhost -U postgres -l` (list databases)
  - Redis: `redis-cli ping` (should return PONG)
  - RabbitMQ: Open http://localhost:15672 (guest/guest)
  - MinIO: Open http://localhost:9001 (minioadmin/minioadmin)

### 1.3 Tạo Makefile

- [ ] Create `Makefile` với các commands:
  ```makefile
  .PHONY: help install dev-setup infra-up up down
  
  help:
  	@echo "Available commands:"
  	@echo "  make install         - Install all dependencies"
  	@echo "  make infra-up        - Start infrastructure only"
  	@echo "  make up              - Start all services"
  	@echo "  make down            - Stop all services"
  	@echo "  make test            - Run all tests"
  	@echo "  make migrate         - Run migrations"
  
  install:
  	@cd services/user-service && uv sync
  	@cd services/product-service && uv sync
  	@cd services/order-service && uv sync
  	@cd apps/web && npm install
  
  infra-up:
  	docker-compose up -d postgres redis rabbitmq minio
  
  up:
  	docker-compose up -d
  
  down:
  	docker-compose down
  
  test:
  	@cd services/user-service && uv run pytest -v
  	@cd services/product-service && uv run pytest -v
  	@cd services/order-service && uv run pytest -v
  	@cd apps/web && npm test
  ```

- [ ] **TEST:** Run `make help`
- [ ] **VERIFY:** Hiển thị danh sách commands

---

## Step 2: User Service Implementation (DDD Architecture)

### 2.1 Domain Layer - User Entity & Value Objects

- [ ] Create folder structure:
  ```
  services/user-service/
  ├── app/
  │   ├── __init__.py
  │   ├── domain/
  │   │   ├── entities/
  │   │   │   └── user.py
  │   │   ├── value_objects/
  │   │   │   ├── email.py
  │   │   │   ├── password.py
  │   │   │   └── role.py
  │   │   ├── repositories/
  │   │   │   └── user_repository.py
  │   │   ├── events/
  │   │   │   └── user_events.py
  │   │   └── exceptions/
  │   │       └── user_exceptions.py
  │   ├── application/
  │   ├── infrastructure/
  │   └── api/
  ├── tests/
  ├── pyproject.toml
  └── run.sh
  ```

- [ ] **Create `domain/value_objects/email.py`:**
  ```python
  from dataclasses import dataclass
  import re
  
  @dataclass(frozen=True)
  class Email:
      value: str
      
      def __post_init__(self):
          if not self.is_valid():
              raise ValueError(f"Email không hợp lệ: {self.value}")
      
      def is_valid(self) -> bool:
          pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
          return bool(re.match(pattern, self.value))
      
      def __str__(self) -> str:
          return self.value
  ```

- [ ] **TEST Email VO:** Create `tests/unit/domain/value_objects/test_email.py`:
  ```python
  import pytest
  from app.domain.value_objects.email import Email
  
  def test_valid_email():
      email = Email("user@example.com")
      assert str(email) == "user@example.com"
  
  def test_invalid_email_raises_exception():
      with pytest.raises(ValueError):
          Email("invalid-email")
  
  def test_email_is_immutable():
      email = Email("test@example.com")
      with pytest.raises(AttributeError):
          email.value = "new@example.com"
  ```

- [ ] **RUN:** `pytest tests/unit/domain/value_objects/test_email.py -v`
- [ ] **VERIFY:** All tests pass ✅

- [ ] **Create `domain/value_objects/password.py`:**
  ```python
  from dataclasses import dataclass
  import bcrypt
  
  @dataclass(frozen=True)
  class Password:
      hashed_value: str
      
      @classmethod
      def create(cls, plain_password: str) -> "Password":
          cls._validate(plain_password)
          hashed = bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt())
          return cls(hashed.decode())
      
      @classmethod
      def from_hash(cls, hashed: str) -> "Password":
          return cls(hashed)
      
      def verify(self, plain_password: str) -> bool:
          return bcrypt.checkpw(
              plain_password.encode(),
              self.hashed_value.encode()
          )
      
      @staticmethod
      def _validate(password: str):
          if len(password) < 8:
              raise ValueError("Mật khẩu phải có ít nhất 8 ký tự")
          if not any(c.isupper() for c in password):
              raise ValueError("Mật khẩu phải có ít nhất 1 chữ hoa")
          if not any(c.islower() for c in password):
              raise ValueError("Mật khẩu phải có ít nhất 1 chữ thường")
          if not any(c.isdigit() for c in password):
              raise ValueError("Mật khẩu phải có ít nhất 1 số")
  ```

- [ ] **TEST Password VO:** `tests/unit/domain/value_objects/test_password.py`
  ```python
  def test_password_hashing():
      password = Password.create("SecurePass123")
      assert password.verify("SecurePass123") is True
  
  def test_weak_password_raises_exception():
      with pytest.raises(ValueError):
          Password.create("weak")
  ```

- [ ] **RUN:** `pytest tests/unit/domain/value_objects/test_password.py -v`
- [ ] **VERIFY:** All tests pass ✅

- [ ] **Create `domain/entities/user.py`:**
  ```python
  from dataclasses import dataclass, field
  from uuid import UUID, uuid4
  from datetime import datetime
  from typing import Optional
  from ..value_objects.email import Email
  from ..value_objects.password import Password
  from ..value_objects.role import UserRole
  
  @dataclass
  class User:
      id: UUID = field(default_factory=uuid4)
      email: Email
      username: str
      password: Password
      first_name: str
      last_name: str
      phone: Optional[str] = None
      role: UserRole = UserRole.CUSTOMER
      is_active: bool = True
      is_verified: bool = False
      created_at: datetime = field(default_factory=datetime.now)
      updated_at: datetime = field(default_factory=datetime.now)
      _events: list = field(default_factory=list, repr=False)
      
      @classmethod
      def create(cls, email: str, username: str, password: str,
                 first_name: str, last_name: str, role: str = "customer") -> "User":
          email_vo = Email(email)
          password_vo = Password.create(password)
          role_vo = UserRole(role)
          
          user = cls(
              email=email_vo,
              username=username.lower(),
              password=password_vo,
              first_name=first_name,
              last_name=last_name,
              role=role_vo
          )
          
          from ..events.user_events import UserRegisteredEvent
          user._add_event(UserRegisteredEvent(
              user_id=user.id,
              email=str(user.email),
              username=user.username,
              role=str(user.role)
          ))
          
          return user
      
      def verify_email(self):
          if self.is_verified:
              raise ValueError("User đã được verify rồi")
          self.is_verified = True
          self.updated_at = datetime.now()
      
      def update_profile(self, first_name: Optional[str] = None,
                        last_name: Optional[str] = None,
                        phone: Optional[str] = None):
          if first_name:
              self.first_name = first_name
          if last_name:
              self.last_name = last_name
          if phone:
              self.phone = phone
          self.updated_at = datetime.now()
      
      @property
      def full_name(self) -> str:
          return f"{self.first_name} {self.last_name}"
      
      def _add_event(self, event):
          self._events.append(event)
      
      def clear_events(self):
          events = self._events.copy()
          self._events.clear()
          return events
  ```

- [ ] **TEST User Entity:** `tests/unit/domain/entities/test_user.py`
  ```python
  def test_create_user_success():
      user = User.create(
          email="test@example.com",
          username="testuser",
          password="SecurePass123",
          first_name="John",
          last_name="Doe"
      )
      assert user.username == "testuser"
      assert user.is_active is True
      assert user.is_verified is False
  
  def test_verify_email_updates_status():
      user = User.create(...)
      user.verify_email()
      assert user.is_verified is True
  
  def test_cannot_verify_already_verified_user():
      user = User.create(...)
      user.verify_email()
      with pytest.raises(ValueError):
          user.verify_email()
  ```

- [ ] **RUN:** `pytest tests/unit/domain/entities/ -v`
- [ ] **VERIFY:** All entity tests pass ✅

### 2.2 Application Layer - Use Cases

- [ ] **Create `application/use_cases/register_user.py`:**
  ```python
  from dataclasses import dataclass
  from uuid import UUID
  from ...domain.entities.user import User
  from ...domain.repositories.user_repository import IUserRepository
  from ...domain.exceptions.user_exceptions import UserAlreadyExistsException
  
  @dataclass
  class RegisterUserCommand:
      email: str
      username: str
      password: str
      first_name: str
      last_name: str
      role: str = "customer"
  
  @dataclass
  class RegisterUserResult:
      user_id: UUID
      email: str
      username: str
      role: str
  
  class RegisterUserUseCase:
      def __init__(self, user_repository: IUserRepository):
          self.repository = user_repository
      
      async def execute(self, command: RegisterUserCommand) -> RegisterUserResult:
          # 1. Check uniqueness
          if await self.repository.exists_by_email(command.email):
              raise UserAlreadyExistsException(f"Email {command.email} đã được sử dụng")
          
          if await self.repository.exists_by_username(command.username):
              raise UserAlreadyExistsException(f"Username {command.username} đã tồn tại")
          
          # 2. Create user (domain logic)
          user = User.create(
              email=command.email,
              username=command.username,
              password=command.password,
              first_name=command.first_name,
              last_name=command.last_name,
              role=command.role
          )
          
          # 3. Save
          saved_user = await self.repository.save(user)
          
          # 4. Publish events (future: event publisher)
          # events = user.clear_events()
          # await event_publisher.publish(events)
          
          # 5. Return result
          return RegisterUserResult(
              user_id=saved_user.id,
              email=str(saved_user.email),
              username=saved_user.username,
              role=str(saved_user.role)
          )
  ```

- [ ] **TEST Use Case:** `tests/unit/application/use_cases/test_register_user.py`
  ```python
  import pytest
  from unittest.mock import AsyncMock, Mock
  
  @pytest.mark.asyncio
  async def test_register_user_success():
      # Mock repository
      mock_repo = Mock(spec=IUserRepository)
      mock_repo.exists_by_email = AsyncMock(return_value=False)
      mock_repo.exists_by_username = AsyncMock(return_value=False)
      mock_repo.save = AsyncMock(return_value=Mock(id=UUID(...), ...))
      
      # Execute use case
      use_case = RegisterUserUseCase(mock_repo)
      command = RegisterUserCommand(
          email="test@example.com",
          username="testuser",
          password="SecurePass123",
          first_name="John",
          last_name="Doe"
      )
      result = await use_case.execute(command)
      
      # Assertions
      assert result.username == "testuser"
      mock_repo.save.assert_called_once()
  
  @pytest.mark.asyncio
  async def test_register_user_duplicate_email_raises_exception():
      mock_repo = Mock(spec=IUserRepository)
      mock_repo.exists_by_email = AsyncMock(return_value=True)
      
      use_case = RegisterUserUseCase(mock_repo)
      command = RegisterUserCommand(...)
      
      with pytest.raises(UserAlreadyExistsException):
          await use_case.execute(command)
  ```

- [ ] **RUN:** `pytest tests/unit/application/ -v`
- [ ] **VERIFY:** All use case tests pass ✅

### 2.3 Infrastructure Layer - Repository Implementation

- [ ] **Create `infrastructure/persistence/models/user_model.py` (SQLAlchemy):**
  ```python
  from sqlalchemy import Column, String, Boolean, DateTime
  from sqlalchemy.dialects.postgresql import UUID
  from sqlalchemy.sql import func
  import uuid
  from .base import Base
  
  class UserModel(Base):
      __tablename__ = "users"
      
      id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
      email = Column(String(255), unique=True, nullable=False, index=True)
      username = Column(String(100), unique=True, nullable=False, index=True)
      password_hash = Column(String(255), nullable=False)
      first_name = Column(String(100))
      last_name = Column(String(100))
      phone = Column(String(20))
      role = Column(String(20), nullable=False, default="customer", index=True)
      is_active = Column(Boolean, default=True)
      is_verified = Column(Boolean, default=False)
      created_at = Column(DateTime(timezone=True), server_default=func.now())
      updated_at = Column(DateTime(timezone=True), onupdate=func.now())
  ```

- [ ] **Create `infrastructure/persistence/repositories/user_repository_impl.py`:**
  ```python
  from uuid import UUID
  from typing import Optional
  from sqlalchemy import select
  from sqlalchemy.ext.asyncio import AsyncSession
  from ....domain.entities.user import User
  from ....domain.repositories.user_repository import IUserRepository
  from ....domain.value_objects.email import Email
  from ..models.user_model import UserModel
  
  class UserRepositoryImpl(IUserRepository):
      def __init__(self, session: AsyncSession):
          self.session = session
      
      async def save(self, user: User) -> User:
          model = self._entity_to_model(user)
          self.session.add(model)
          await self.session.commit()
          await self.session.refresh(model)
          return self._model_to_entity(model)
      
      async def find_by_id(self, user_id: UUID) -> Optional[User]:
          result = await self.session.execute(
              select(UserModel).where(UserModel.id == user_id)
          )
          model = result.scalar_one_or_none()
          return self._model_to_entity(model) if model else None
      
      async def exists_by_email(self, email: str) -> bool:
          result = await self.session.execute(
              select(UserModel).where(UserModel.email == email.lower())
          )
          return result.scalar_one_or_none() is not None
      
      def _entity_to_model(self, user: User) -> UserModel:
          return UserModel(
              id=user.id,
              email=str(user.email),
              username=user.username,
              password_hash=user.password.hashed_value,
              first_name=user.first_name,
              last_name=user.last_name,
              phone=user.phone,
              role=str(user.role),
              is_active=user.is_active,
              is_verified=user.is_verified
          )
      
      def _model_to_entity(self, model: UserModel) -> User:
          from ....domain.value_objects.password import Password
          from ....domain.value_objects.role import UserRole
          
          return User(
              id=model.id,
              email=Email(model.email),
              username=model.username,
              password=Password.from_hash(model.password_hash),
              first_name=model.first_name,
              last_name=model.last_name,
              phone=model.phone,
              role=UserRole(model.role),
              is_active=model.is_active,
              is_verified=model.is_verified,
              created_at=model.created_at,
              updated_at=model.updated_at
          )
  ```

- [ ] **TEST Repository:** `tests/integration/repositories/test_user_repository.py`
  ```python
  @pytest.mark.asyncio
  async def test_save_and_find_user(test_db_session):
      repo = UserRepositoryImpl(test_db_session)
      
      user = User.create(
          email="test@example.com",
          username="testuser",
          password="SecurePass123",
          first_name="John",
          last_name="Doe"
      )
      
      saved = await repo.save(user)
      found = await repo.find_by_id(saved.id)
      
      assert found is not None
      assert found.username == "testuser"
  ```

- [ ] **RUN:** `pytest tests/integration/repositories/ -v`
- [ ] **VERIFY:** Integration tests pass ✅

### 2.4 API Layer - FastAPI Endpoints

- [ ] **Create `api/v1/auth.py`:**
  ```python
  from fastapi import APIRouter, Depends, HTTPException, status
  from sqlalchemy.ext.asyncio import AsyncSession
  from ...api.schemas.auth_schema import RegisterRequest, LoginRequest, AuthResponse
  from ...application.use_cases.register_user import RegisterUserUseCase, RegisterUserCommand
  from ...infrastructure.persistence.database import get_db
  from ...infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl
  
  router = APIRouter(prefix="/auth", tags=["auth"])
  
  @router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
  async def register(
      request: RegisterRequest,
      db: AsyncSession = Depends(get_db)
  ):
      try:
          repository = UserRepositoryImpl(db)
          use_case = RegisterUserUseCase(repository)
          
          command = RegisterUserCommand(
              email=request.email,
              username=request.username,
              password=request.password,
              first_name=request.first_name,
              last_name=request.last_name,
              role=request.role
          )
          
          result = await use_case.execute(command)
          
          return AuthResponse(
              id=str(result.user_id),
              email=result.email,
              username=result.username,
              role=result.role
          )
      except UserAlreadyExistsException as e:
          raise HTTPException(status_code=409, detail=str(e))
      except ValueError as e:
          raise HTTPException(status_code=400, detail=str(e))
  ```

- [ ] **TEST API Endpoint:** `tests/e2e/test_auth_api.py`
  ```python
  from httpx import AsyncClient
  import pytest
  
  @pytest.mark.asyncio
  async def test_register_success(test_client: AsyncClient):
      response = await test_client.post("/api/v1/auth/register", json={
          "email": "test@example.com",
          "username": "testuser",
          "password": "SecurePass123",
          "first_name": "John",
          "last_name": "Doe",
          "role": "customer"
      })
      
      assert response.status_code == 201
      data = response.json()
      assert data["username"] == "testuser"
      assert "id" in data
  
  @pytest.mark.asyncio
  async def test_register_duplicate_email_returns_409(test_client):
      # First registration
      await test_client.post("/api/v1/auth/register", json={...})
      
      # Second registration with same email
      response = await test_client.post("/api/v1/auth/register", json={...})
      assert response.status_code == 409
  ```

- [ ] **RUN:** `pytest tests/e2e/ -v`
- [ ] **VERIFY:** E2E tests pass ✅

### 2.5 Service Setup & Manual Testing

- [ ] Create `pyproject.toml`:
  ```toml
  [project]
  name = "user-service"
  version = "1.0.0"
  dependencies = [
      "fastapi>=0.100.0",
      "uvicorn[standard]>=0.23.0",
      "sqlalchemy>=2.0.0",
      "asyncpg>=0.28.0",
      "pydantic>=2.0.0",
      "pyjwt>=2.8.0",
      "bcrypt>=4.0.0",
      "redis>=5.0.0"
  ]
  ```

- [ ] Create `run.sh`:
  ```bash
  #!/bin/bash
  export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/user_db"
  uv run alembic upgrade head
  uv run uvicorn app.main:app --reload --port 8001
  ```

- [ ] **MANUAL TEST:**
  - [ ] Run `chmod +x run.sh && ./run.sh`
  - [ ] Open http://localhost:8001/docs
  - [ ] Test POST /auth/register với valid data → 201
  - [ ] Test POST /auth/register với duplicate email → 409
  - [ ] Test GET /health → 200

- [ ] **VERIFY:** 
  - ✅ Service starts without errors
  - ✅ Swagger UI accessible
  - ✅ Database migrations applied
  - ✅ API endpoints working

- [ ] **RUN ALL TESTS:** `pytest -v --cov=app`
- [ ] **VERIFY:** Coverage ≥ 80%

### 2.6 Progress Report

```
✅ Completed Step 2 - User Service (DDD Architecture)
   - Domain Layer: User entity, Email VO, Password VO, Role VO ✅
   - Application Layer: RegisterUser use case ✅
   - Infrastructure Layer: UserRepository implementation ✅
   - API Layer: Auth endpoints (register, login) ✅
   - Tests: 
     • Unit tests (domain): 8/8 passed ✅
     • Unit tests (application): 5/5 passed ✅
     • Integration tests (repository): 6/6 passed ✅
     • E2E tests (API): 4/4 passed ✅
   - Manual testing: Service running on :8001 ✅
   - Coverage: 85% ✅
   
   Next: Step 3 - Product Service
```

---

## Step 3: Product Service (Similar DDD Structure)

- [ ] Follow same DDD structure as User Service
- [ ] Domain: Product entity, Category entity, Money VO, SKU VO
- [ ] Application: CreateProduct, UpdateProduct, UploadImage use cases
- [ ] Infrastructure: ProductRepository, MinIO storage service
- [ ] API: Product CRUD endpoints
- [ ] Tests: Unit → Integration → E2E
- [ ] **VERIFY:** All tests pass, service running on :8002

---

## Step 4: Order Service (DDD + Aggregate Pattern)

- [ ] Domain: Order (aggregate root), OrderItem entity, OrderStatus VO, Address VO
- [ ] Application: CreateOrder, UpdateOrderStatus use cases
- [ ] Infrastructure: OrderRepository, HTTP clients (User Service, Product Service)
- [ ] API: Order endpoints
- [ ] Tests: Unit → Integration → E2E
- [ ] **VERIFY:** All tests pass, service running on :8003

---

## Step 5: Notification Service

- [ ] RabbitMQ consumer setup
- [ ] Event handlers (order.created, order.shipped)
- [ ] Email service với SMTP
- [ ] Email templates
- [ ] Tests: Consumer tests, email service tests
- [ ] **VERIFY:** Service consuming events, emails sent

---

## Step 6: API Gateway Implementation

### 6.1 Gateway Service Setup

- [ ] Create `infra/gateway/` structure
- [ ] FastAPI app với middleware (auth, logging)
- [ ] Circuit breaker implementation
- [ ] HTTP client với retry logic
- [ ] Proxy routes to backend services
- [ ] Tests: Unit → Integration → E2E
- [ ] **VERIFY:** Gateway running on :8000

### 6.2 Nginx Configuration

- [ ] Create `infra/docker/nginx/nginx.conf`
- [ ] Create `infra/docker/nginx/default.conf`
- [ ] Rate limiting zones
- [ ] Proxy to API Gateway
- [ ] **TEST:** `docker-compose up nginx`
- [ ] **VERIFY:** Nginx accessible on :80

---

## Step 7: Frontend (Next.js + Redux)

### 7.1 Project Setup

- [ ] `npx create-next-app@latest apps/web`
- [ ] Setup Shadcn/UI
- [ ] Setup Tailwind CSS
- [ ] Install Redux Toolkit, React Redux, Redux Persist
- [ ] Create folder structure

### 7.2 Redux Store

- [ ] Create `store/index.ts`
- [ ] Create `store/slices/authSlice.ts`
- [ ] Create `store/slices/cartSlice.ts`
- [ ] Setup Redux Persist
- [ ] Tests: Slice tests

### 7.3 API Client

- [ ] Create `lib/api/client.ts` (Axios)
- [ ] Request interceptor (add JWT)
- [ ] Response interceptor (refresh token logic)
- [ ] Create `lib/api/auth.ts`, `products.ts`, `orders.ts`

### 7.4 Components

- [ ] Auth components: LoginForm, RegisterForm
- [ ] Product components: ProductCard, ProductList
- [ ] Order components: OrderCard, OrderList
- [ ] Layout components: Header, Sidebar
- [ ] Tests: Component tests

### 7.5 Pages & Routes

- [ ] (auth)/login, register
- [ ] (shop)/products, products/[slug], cart, checkout
- [ ] (dashboard)/dashboard, products, orders
- [ ] Tests: Page tests

- [ ] **MANUAL TEST:** `npm run dev`
- [ ] **VERIFY:** 
  - Frontend accessible on :3000
  - Login works, JWT stored
  - Add to cart works, Redux state updates
  - Checkout creates order

---

## Step 8: Full System Integration Testing

### 8.1 Start All Services

- [ ] `make infra-up` (postgres, redis, rabbitmq, minio)
- [ ] Start backend services in separate terminals
- [ ] Start API Gateway
- [ ] Start Nginx
- [ ] Start Frontend

### 8.2 Test Complete Flows

**Flow 1: User Registration & Login**
- [ ] Register customer → Success
- [ ] Login → Receive JWT
- [ ] Access protected route → Success

**Flow 2: Vendor Creates Product**
- [ ] Register vendor → Wait for admin approval
- [ ] Admin approves vendor
- [ ] Vendor creates product với images → Success
- [ ] Product visible in listing

**Flow 3: Customer Orders**
- [ ] Browse products
- [ ] Add to cart (multiple vendors)
- [ ] Checkout → Create order
- [ ] Verify: Order created, inventory decreased, email sent

**Flow 4: Vendor Manages Order**
- [ ] Vendor sees order
- [ ] Update status: pending → confirmed → shipped
- [ ] Customer receives notifications

### 8.3 Cross-Service Tests

- [ ] Order Service can call User Service
- [ ] Order Service can call Product Service
- [ ] Events flow through RabbitMQ
- [ ] Notifications sent

### 8.4 Monitoring

- [ ] Prometheus scraping metrics
- [ ] Grafana dashboards showing data
- [ ] All /health endpoints healthy

- [ ] **VERIFY:** ✅ Toàn bộ hệ thống hoạt động end-to-end

---

## 📊 Progress Tracking Template

Sau mỗi major step, báo cáo theo format:

```
✅ Completed Step [N] - [Service Name]
   - Files created: [count]
   - Tests:
     • Unit: X/X passed ✅
     • Integration: Y/Y passed ✅
     • E2E: Z/Z passed ✅
   - Coverage: [percentage]%
   - Manual testing: ✅ Service running on :[port]
   - Status: ✅ READY
   
   Next: Step [N+1]
```

---

## 🎯 Kết Luận

Checklist này đảm bảo:
- ✅ Triển khai đúng thứ tự (Domain → Application → Infrastructure → API)
- ✅ Test sau mỗi component
- ✅ Verify trước khi tiếp tục
- ✅ Track progress rõ ràng
- ✅ Đảm bảo quality gates

**AI Agent:** Follow checklist này từng bước, không skip, không tự ý thay đổi thứ tự!


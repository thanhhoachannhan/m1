# 🏛️ Domain-Driven Design (DDD) Architecture

> **Mục đích:** Giải thích chi tiết DDD patterns được sử dụng trong backend services.

---

## 🎯 DDD Là Gì?

**Domain-Driven Design** là một approach để xây dựng software phức tạp bằng cách:
- Tập trung vào **domain logic** (business logic) là core
- Chia code thành **layers rõ ràng**
- Sử dụng **rich domain models** thay vì anemic models
- **Business rules** nằm trong domain entities, không scatter trong services

---

## 📐 4 Layers Architecture

```
┌──────────────────────────────────────────────────────┐
│  1. API Layer (Presentation)                         │
│     - FastAPI routers                                │
│     - Request/Response DTOs (Pydantic)               │
│     - HTTP concerns                                  │
└─────────────────────┬────────────────────────────────┘
                      │ Calls
                      ▼
┌──────────────────────────────────────────────────────┐
│  2. Application Layer                                │
│     - Use Cases (Commands → Results)                 │
│     - Orchestration logic                            │
│     - DTO ↔ Entity mapping                          │
└─────────────────────┬────────────────────────────────┘
                      │ Uses
                      ▼
┌──────────────────────────────────────────────────────┐
│  3. Domain Layer (Core)                              │
│     - Entities (rich models)                         │
│     - Value Objects                                  │
│     - Domain Services                                │
│     - Repository Interfaces                          │
│     - Business rules                                 │
└─────────────────────┬────────────────────────────────┘
                      │ Implements
                      ▼
┌──────────────────────────────────────────────────────┐
│  4. Infrastructure Layer                             │
│     - Repository Implementations (SQLAlchemy)        │
│     - External service adapters                      │
│     - Message bus (RabbitMQ)                         │
│     - Storage (MinIO)                                │
└──────────────────────────────────────────────────────┘
```

**Dependency Rule:**
- ✅ API → Application → Domain ✅
- ✅ Infrastructure → Domain (implements interfaces) ✅
- ❌ Domain KHÔNG depend bất kỳ layer nào ❌

---

## 🧱 Domain Layer Components

### 1. Entity (Rich Domain Model)

**Đặc điểm:**
- Có identity (ID unique)
- Có lifecycle (create, update, delete)
- Chứa business logic (methods)
- Mutable (có thể thay đổi state)

**Example: User Entity**

```python
@dataclass
class User:
    id: UUID
    email: Email  # Value Object
    username: str
    password: Password  # Value Object
    role: UserRole  # Value Object
    is_verified: bool = False
    _events: list = field(default_factory=list)
    
    @classmethod
    def create(cls, email: str, username: str, password: str) -> "User":
        """Factory method - tạo user mới"""
        # Validation trong Value Objects
        email_vo = Email(email)
        password_vo = Password.create(password)
        
        user = cls(
            id=uuid4(),
            email=email_vo,
            username=username,
            password=password_vo
        )
        
        # Emit domain event
        user._add_event(UserRegisteredEvent(...))
        return user
    
    def verify_email(self):
        """Business method"""
        if self.is_verified:
            raise InvalidUserStateException("User đã verified rồi")
        self.is_verified = True
        self.updated_at = datetime.now()
    
    def update_profile(self, first_name: str, last_name: str):
        """Business method"""
        self.first_name = first_name
        self.last_name = last_name
        self.updated_at = datetime.now()
```

**Key Points:**
- ✅ Business logic ở trong entity (verify_email, update_profile)
- ✅ Factory method để create (không dùng `__init__` trực tiếp)
- ✅ Emit domain events
- ✅ Validate trong Value Objects

### 2. Value Object (Immutable)

**Đặc điểm:**
- KHÔNG có identity (so sánh bằng giá trị)
- Immutable (không thể thay đổi sau khi tạo)
- Chứa validation logic
- Nhỏ, focused

**Example: Email Value Object**

```python
@dataclass(frozen=True)  # frozen=True → immutable
class Email:
    value: str
    
    def __post_init__(self):
        if not self._is_valid():
            raise ValueError(f"Email không hợp lệ: {self.value}")
    
    def _is_valid(self) -> bool:
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, self.value))
    
    def __str__(self) -> str:
        return self.value
```

**Example: Money Value Object**

```python
@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "VND"
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Amount không được âm")
    
    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Khác currency, không cộng được")
        return Money(self.amount + other.amount, self.currency)
    
    def multiply(self, factor: int) -> "Money":
        return Money(self.amount * factor, self.currency)
```

**Key Points:**
- ✅ Immutable (frozen=True)
- ✅ Validation trong __post_init__
- ✅ Business operations (add, multiply)
- ✅ No identity (compare by value)

### 3. Repository Interface (Domain Layer)

**Đặc điểm:**
- Interface (abstract class) trong Domain Layer
- Implementation trong Infrastructure Layer
- Trả về Domain Entities, không phải ORM models

**Example: IUserRepository**

```python
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

class IUserRepository(ABC):
    @abstractmethod
    async def save(self, user: User) -> User:
        """Save hoặc update user"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Tìm user by ID"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: Email) -> Optional[User]:
        """Tìm user by email"""
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Check email tồn tại"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """Delete user"""
        pass
```

**Key Points:**
- ✅ Interface trong Domain, implementation trong Infrastructure
- ✅ Work với Domain Entities (User), không phải ORM models
- ✅ Abstract methods

### 4. Domain Event

**Đặc điểm:**
- Represent something đã xảy ra trong domain
- Immutable
- Past tense naming (UserRegistered, OrderCreated)

**Example: UserRegisteredEvent**

```python
@dataclass(frozen=True)
class UserRegisteredEvent:
    event_id: UUID = field(default_factory=uuid4)
    user_id: UUID
    email: str
    username: str
    role: str
    timestamp: datetime = field(default_factory=datetime.now)
```

---

## 🔧 Application Layer Components

### Use Case (Command → Result)

**Đặc điểm:**
- Orchestrate domain logic
- Transaction boundary
- Map DTO ↔ Entity
- Call repository

**Structure:**
```python
# Input DTO
@dataclass
class RegisterUserCommand:
    email: str
    username: str
    password: str

# Output DTO
@dataclass
class RegisterUserResult:
    user_id: UUID
    email: str
    username: str

# Use Case
class RegisterUserUseCase:
    def __init__(self, repository: IUserRepository):
        self.repository = repository
    
    async def execute(self, command: RegisterUserCommand) -> RegisterUserResult:
        # 1. Validate uniqueness
        if await self.repository.exists_by_email(command.email):
            raise UserAlreadyExistsException(...)
        
        # 2. Create domain entity (business logic)
        user = User.create(
            email=command.email,
            username=command.username,
            password=command.password
        )
        
        # 3. Persist
        saved_user = await self.repository.save(user)
        
        # 4. Publish events
        events = user.clear_events()
        # await event_publisher.publish(events)
        
        # 5. Return result
        return RegisterUserResult(
            user_id=saved_user.id,
            email=str(saved_user.email),
            username=saved_user.username
        )
```

**Key Points:**
- ✅ Command/Result pattern (clear input/output)
- ✅ Business logic ở domain (User.create)
- ✅ Use case chỉ orchestrate
- ✅ Transaction boundary

---

## 🔌 Infrastructure Layer Components

### Repository Implementation

**Đặc điểm:**
- Implement interface từ Domain
- Work với ORM models (SQLAlchemy)
- Map Entity ↔ ORM Model

**Example:**

```python
class UserRepositoryImpl(IUserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> User:
        # Convert Entity → ORM Model
        model = self._entity_to_model(user)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        
        # Convert ORM Model → Entity
        return self._model_to_entity(model)
    
    def _entity_to_model(self, user: User) -> UserModel:
        """Domain Entity → ORM Model"""
        return UserModel(
            id=user.id,
            email=str(user.email),  # VO → string
            password_hash=user.password.hashed_value,  # VO → string
            role=str(user.role),  # VO → string
            ...
        )
    
    def _model_to_entity(self, model: UserModel) -> User:
        """ORM Model → Domain Entity"""
        return User(
            id=model.id,
            email=Email(model.email),  # string → VO
            password=Password.from_hash(model.password_hash),  # string → VO
            role=UserRole(model.role),  # string → VO
            ...
        )
```

**Key Points:**
- ✅ Mapping Entity ↔ Model
- ✅ Value Objects → Primitives (và ngược lại)
- ✅ Async database operations

---

## 🎨 API Layer Components

### FastAPI Router

**Đặc điểm:**
- HTTP concerns
- Request/Response DTOs (Pydantic)
- Dependency injection
- Call use case

**Example:**

```python
from fastapi import APIRouter, Depends, HTTPException
from .schemas import RegisterRequest, RegisterResponse

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        # Dependency injection
        repository = UserRepositoryImpl(db)
        use_case = RegisterUserUseCase(repository)
        
        # Map Request → Command
        command = RegisterUserCommand(
            email=request.email,
            username=request.username,
            password=request.password
        )
        
        # Execute use case
        result = await use_case.execute(command)
        
        # Map Result → Response
        return RegisterResponse(
            id=str(result.user_id),
            email=result.email,
            username=result.username
        )
    except UserAlreadyExistsException as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**Key Points:**
- ✅ Request validation (Pydantic)
- ✅ Dependency injection (repository, use case)
- ✅ Exception → HTTP status codes
- ✅ Map Request → Command → Result → Response

---

## 🎯 Aggregate Pattern (Order Service)

### Aggregate Root: Order

**Đặc điểm:**
- Order là root, OrderItem là child entity
- Mọi thao tác với OrderItem PHẢI qua Order
- Transaction boundary = Aggregate
- Đảm bảo invariants (total luôn đúng)

**Example:**

```python
@dataclass
class Order:
    id: UUID
    customer_id: UUID
    items: List[OrderItem]  # Aggregated entities
    status: OrderStatus
    total_amount: Money
    
    @classmethod
    def create(cls, customer_id: UUID, items: List[dict]) -> "Order":
        """Tạo order mới"""
        order_items = [
            OrderItem(
                product_id=item['product_id'],
                quantity=item['quantity'],
                unit_price=Money(item['price'])
            )
            for item in items
        ]
        
        order = cls(
            id=uuid4(),
            customer_id=customer_id,
            items=order_items,
            status=OrderStatus.PENDING,
            total_amount=Money(0)
        )
        
        order._recalculate_total()
        order._add_event(OrderCreatedEvent(...))
        return order
    
    def add_item(self, product_id: UUID, quantity: int, price: Money):
        """Thêm item (maintain invariants)"""
        # Check if exists
        existing = next((i for i in self.items if i.product_id == product_id), None)
        if existing:
            existing.quantity += quantity
        else:
            self.items.append(OrderItem(product_id, quantity, price))
        
        self._recalculate_total()  # Maintain invariant
    
    def confirm(self):
        """Confirm order"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateException("Chỉ confirm được order PENDING")
        
        self.status = OrderStatus.CONFIRMED
        self._add_event(OrderConfirmedEvent(...))
    
    def _recalculate_total(self):
        """Private - maintain invariant"""
        self.total_amount = sum(
            (item.unit_price.multiply(item.quantity) for item in self.items),
            Money(0)
        )
```

**Key Points:**
- ✅ Order = aggregate root
- ✅ OrderItems không tồn tại độc lập
- ✅ Maintain invariants (total luôn đúng)
- ✅ Transaction boundary

---

## ✅ DDD Benefits

| Benefit | Mô Tả |
|---------|-------|
| **Separation of Concerns** | Mỗi layer có responsibility rõ ràng |
| **Testability** | Domain logic test được mà không cần DB |
| **Maintainability** | Business logic tập trung, dễ sửa |
| **Flexibility** | Đổi DB/framework không ảnh hưởng domain |
| **Rich Models** | Business rules trong entities, không scatter |
| **Clear Boundaries** | Biết code nằm ở layer nào |

---

## 📋 DDD Checklist

Khi implement service, đảm bảo:

- [ ] Domain Layer:
  - [ ] Entities có business methods (không anemic)
  - [ ] Value Objects immutable và validate
  - [ ] Repository interfaces (không implementations)
  - [ ] Domain events defined
  - [ ] KHÔNG import FastAPI, SQLAlchemy

- [ ] Application Layer:
  - [ ] Use cases với Command/Result pattern
  - [ ] Orchestrate domain logic
  - [ ] DTO mapping
  - [ ] Transaction boundaries rõ ràng

- [ ] Infrastructure Layer:
  - [ ] Repository implementations
  - [ ] ORM models separate từ domain entities
  - [ ] Mapping Entity ↔ Model
  - [ ] External adapters (HTTP clients, messaging)

- [ ] API Layer:
  - [ ] Request/Response DTOs (Pydantic)
  - [ ] Dependency injection
  - [ ] Exception handling
  - [ ] HTTP status codes đúng

---

**Tiếp theo:** Đọc `11-implementation-checklist.md` để bắt đầu implement theo DDD.


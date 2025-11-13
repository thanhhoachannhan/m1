# 🧪 Testing Strategy - Chiến Lược Kiểm Thử

> **Mục đích:** Hướng dẫn viết tests cho tất cả layers và components.

---

## 📊 Test Pyramid

```
                  ▲
                /   \
              /  E2E  \          ← Ít tests, chậm, test flows
            /  Tests   \
          /______________\
         /                \
       / Integration Tests \    ← Tests với DB, external services
     /______________________\
    /                        \
  /      Unit Tests           \  ← Nhiều tests, nhanh, test logic
/____________________________\
```

**Phân bổ:**
- 70% Unit tests
- 20% Integration tests
- 10% E2E tests

---

## 🎯 Test Coverage Requirements

| Layer | Minimum Coverage | Test Type |
|-------|-----------------|-----------|
| Domain Entities | 90% | Unit |
| Value Objects | 95% | Unit |
| Use Cases | 85% | Unit (mock repo) |
| Repositories | 80% | Integration (real DB) |
| API Endpoints | 75% | E2E (HTTP) |
| Frontend Components | 70% | Unit + Integration |

---

## 🧱 Backend Testing

### 1. Domain Layer (Unit Tests)

**Mục đích:** Test business logic, KHÔNG cần database

**Test gì:**
- Entity creation
- Entity business methods
- Value Object validation
- Value Object immutability
- Domain events

**Example: `tests/unit/domain/entities/test_user.py`**

```python
import pytest
from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.exceptions.user_exceptions import InvalidUserStateException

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
    assert len(user.clear_events()) == 1  # UserRegisteredEvent

def test_create_user_with_invalid_email_raises_exception():
    with pytest.raises(ValueError, match="Email không hợp lệ"):
        User.create(
            email="invalid-email",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )

def test_verify_email_updates_status():
    user = User.create(...)
    user.verify_email()
    
    assert user.is_verified is True

def test_cannot_verify_already_verified_user():
    user = User.create(...)
    user.verify_email()
    
    with pytest.raises(InvalidUserStateException):
        user.verify_email()

def test_update_profile_updates_timestamp():
    user = User.create(...)
    old_updated_at = user.updated_at
    
    import time
    time.sleep(0.01)
    
    user.update_profile(first_name="Jane")
    
    assert user.first_name == "Jane"
    assert user.updated_at > old_updated_at
```

**Run:**
```bash
pytest tests/unit/domain/ -v
```

---

### 2. Application Layer (Unit Tests với Mocks)

**Mục đích:** Test use case logic, mock repositories

**Test gì:**
- Use case happy path
- Use case error handling
- Command validation
- Repository interactions (mocked)

**Example: `tests/unit/application/test_register_user.py`**

```python
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4
from app.application.use_cases.register_user import RegisterUserUseCase, RegisterUserCommand
from app.domain.exceptions.user_exceptions import UserAlreadyExistsException

@pytest.mark.asyncio
async def test_register_user_success():
    # Arrange: Mock repository
    mock_repo = Mock()
    mock_repo.exists_by_email = AsyncMock(return_value=False)
    mock_repo.exists_by_username = AsyncMock(return_value=False)
    mock_repo.save = AsyncMock(return_value=Mock(
        id=uuid4(),
        email="test@example.com",
        username="testuser",
        role="customer"
    ))
    
    # Act: Execute use case
    use_case = RegisterUserUseCase(mock_repo)
    command = RegisterUserCommand(
        email="test@example.com",
        username="testuser",
        password="SecurePass123",
        first_name="John",
        last_name="Doe"
    )
    result = await use_case.execute(command)
    
    # Assert
    assert result.username == "testuser"
    mock_repo.exists_by_email.assert_called_once()
    mock_repo.save.assert_called_once()

@pytest.mark.asyncio
async def test_register_user_duplicate_email_raises_exception():
    # Arrange
    mock_repo = Mock()
    mock_repo.exists_by_email = AsyncMock(return_value=True)
    
    # Act & Assert
    use_case = RegisterUserUseCase(mock_repo)
    command = RegisterUserCommand(...)
    
    with pytest.raises(UserAlreadyExistsException):
        await use_case.execute(command)
```

**Run:**
```bash
pytest tests/unit/application/ -v
```

---

### 3. Infrastructure Layer (Integration Tests)

**Mục đích:** Test với real database/services

**Test gì:**
- Repository CRUD operations
- Database queries
- Entity-Model mapping
- RabbitMQ messaging
- MinIO file operations

**Fixtures: `tests/conftest.py`**

```python
import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.infrastructure.persistence.models.base import Base

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/test_db"

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def engine():
    engine = create_async_engine(DATABASE_URL, echo=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()

@pytest.fixture
async def db_session(engine):
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
        await session.rollback()
```

**Example: `tests/integration/repositories/test_user_repository.py`**

```python
import pytest
from app.domain.entities.user import User
from app.infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl

@pytest.mark.asyncio
async def test_save_and_find_user(db_session):
    # Arrange
    repo = UserRepositoryImpl(db_session)
    user = User.create(
        email="test@example.com",
        username="testuser",
        password="SecurePass123",
        first_name="John",
        last_name="Doe"
    )
    
    # Act: Save
    saved_user = await repo.save(user)
    
    # Assert: Find by ID
    found_user = await repo.find_by_id(saved_user.id)
    assert found_user is not None
    assert found_user.username == "testuser"
    assert found_user.email.value == "test@example.com"

@pytest.mark.asyncio
async def test_exists_by_email(db_session):
    repo = UserRepositoryImpl(db_session)
    
    # Initially not exists
    assert await repo.exists_by_email("new@example.com") is False
    
    # Create user
    user = User.create(email="new@example.com", ...)
    await repo.save(user)
    
    # Now exists
    assert await repo.exists_by_email("new@example.com") is True
```

**Run:**
```bash
pytest tests/integration/ -v
```

---

### 4. API Layer (E2E Tests)

**Mục đích:** Test complete HTTP request/response

**Test gì:**
- Authentication flow
- Authorization (RBAC)
- Request validation
- Response format
- Status codes

**Fixtures:**

```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.fixture
async def test_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def customer_token(test_client):
    # Register and login
    await test_client.post("/api/v1/auth/register", json={...})
    response = await test_client.post("/api/v1/auth/login", json={
        "username": "customer",
        "password": "SecurePass123"
    })
    return response.json()["access_token"]
```

**Example: `tests/e2e/test_auth_api.py`**

```python
import pytest
from httpx import AsyncClient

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
async def test_login_with_valid_credentials(test_client: AsyncClient):
    # First register
    await test_client.post("/api/v1/auth/register", json={...})
    
    # Then login
    response = await test_client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "SecurePass123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data

@pytest.mark.asyncio
async def test_protected_endpoint_without_token_returns_401(test_client):
    response = await test_client.get("/api/v1/users/me")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_protected_endpoint_with_token_returns_200(test_client, customer_token):
    response = await test_client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert response.status_code == 200
```

**Run:**
```bash
pytest tests/e2e/ -v
```

---

## 🎨 Frontend Testing

### Component Tests

**`__tests__/components/product-card.test.tsx`:**

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { Provider } from 'react-redux'
import { store } from '@/store'
import { ProductCard } from '@/components/products/product-card'

describe('ProductCard', () => {
  const mockProduct = {
    id: '1',
    name: 'Test Product',
    slug: 'test-product',
    price: 100000,
    compare_price: 150000,
    image: '/test.jpg',
    vendor_id: 'vendor-1',
    vendor_name: 'Test Vendor',
  }
  
  it('renders product info correctly', () => {
    render(
      <Provider store={store}>
        <ProductCard product={mockProduct} />
      </Provider>
    )
    
    expect(screen.getByText('Test Product')).toBeInTheDocument()
    expect(screen.getByText('100,000 ₫')).toBeInTheDocument()
  })
  
  it('shows discount badge', () => {
    render(
      <Provider store={store}>
        <ProductCard product={mockProduct} />
      </Provider>
    )
    
    expect(screen.getByText('-33%')).toBeInTheDocument()
  })
  
  it('dispatches addItem when add to cart clicked', () => {
    render(
      <Provider store={store}>
        <ProductCard product={mockProduct} />
      </Provider>
    )
    
    const addButton = screen.getByRole('button', { name: /thêm vào giỏ/i })
    fireEvent.click(addButton)
    
    const state = store.getState()
    expect(state.cart.items).toHaveLength(1)
    expect(state.cart.items[0].product_id).toBe('1')
  })
})
```

---

## 📝 Test Commands

### Backend
```bash
# All tests
pytest -v

# Unit tests only
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# E2E tests
pytest tests/e2e/ -v

# With coverage
pytest --cov=app --cov-report=html

# Specific file
pytest tests/unit/domain/test_user.py::test_create_user -v
```

### Frontend
```bash
# All tests
npm test

# Watch mode
npm test -- --watch

# Coverage
npm test -- --coverage
```

---

## ✅ Test Checklist

Mỗi khi code component mới:

- [ ] Write unit tests (domain/application)
- [ ] Run tests → All pass
- [ ] Write integration tests (infrastructure)
- [ ] Run tests → All pass
- [ ] Write E2E tests (API)
- [ ] Run tests → All pass
- [ ] Check coverage ≥ minimum
- [ ] Manual testing
- [ ] ✅ Done

---

**Tiếp theo:** Đọc `10-deployment.md` để hiểu deployment.


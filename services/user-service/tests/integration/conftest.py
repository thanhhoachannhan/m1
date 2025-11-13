"""
Integration test fixtures
Provides database session for integration testing.
"""
import pytest
import asyncio
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.infrastructure.persistence.database import Base

# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/user_db"


@pytest.fixture(scope="function")
def event_loop():
    """Create event loop for each test function."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_engine():
    """Create test database engine for each test."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,  # Disable SQL logging in tests
        future=True,
        poolclass=pool.NullPool  # Don't pool connections for tests
    )
    yield engine
    await engine.dispose()


@pytest.fixture(scope="function")
async def test_db_session(test_engine):
    """
    Create a clean database session for each test.
    
    Creates a new connection and transaction for each test,
    then rolls back after test completes (cleanup).
    """
    # Create async session
    connection = await test_engine.connect()
    transaction = await connection.begin()
    
    # Create session bound to connection
    session = AsyncSession(
        bind=connection,
        expire_on_commit=False
    )
    
    yield session
    
    # Cleanup: rollback transaction and close
    await session.close()
    await transaction.rollback()
    await connection.close()


@pytest.fixture
def valid_user_data():
    """Valid user creation data."""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "SecurePass123",
        "first_name": "John",
        "last_name": "Doe",
        "role": "customer"
    }


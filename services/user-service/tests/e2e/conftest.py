"""
E2E test fixtures
Provides FastAPI test client and database session.
"""
import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from app.main import app
from app.infrastructure.persistence.database import Base, get_db

# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/user_db"


@pytest.fixture(scope="function")
def event_loop():
    """Create event loop for each test."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
        poolclass=pool.NullPool
    )
    yield engine
    await engine.dispose()


@pytest.fixture(scope="function")
async def test_db_session(test_engine):
    """Create test database session with transaction rollback."""
    connection = await test_engine.connect()
    transaction = await connection.begin()
    
    session = AsyncSession(
        bind=connection,
        expire_on_commit=False
    )
    
    yield session
    
    await session.close()
    await transaction.rollback()
    await connection.close()


@pytest.fixture(scope="function")
async def test_client(test_db_session):
    """
    Create FastAPI test client.
    
    Overrides get_db dependency to use test database session.
    """
    # Override get_db dependency
    async def override_get_db():
        yield test_db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Create async client
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    
    # Clear overrides
    app.dependency_overrides.clear()


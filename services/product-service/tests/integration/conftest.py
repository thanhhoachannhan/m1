"""Integration test fixtures."""
import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.infrastructure.persistence.database import Base

# Use main database for integration tests (will be rolled back)
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/product_db"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool
    )
    
    # Tables should already exist from migrations
    # Just yield engine
    yield engine
    
    await engine.dispose()


@pytest.fixture
async def db_session(test_engine):
    """Create async database session for testing."""
    async_session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session_maker() as session:
        yield session
        await session.rollback()


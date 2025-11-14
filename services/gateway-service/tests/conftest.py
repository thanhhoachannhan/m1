"""Pytest configuration for Gateway Service tests."""
import pytest
import sys
from pathlib import Path

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir.parent))


@pytest.fixture
def valid_jwt_token():
    """Fixture for valid JWT token."""
    import jwt
    from app.middleware.auth import JWT_SECRET_KEY, JWT_ALGORITHM
    
    payload = {
        "user_id": "123e4567-e89b-12d3-a456-426614174000",
        "email": "test@example.com",
        "role": "customer"
    }
    
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token


@pytest.fixture
def admin_jwt_token():
    """Fixture for admin JWT token."""
    import jwt
    from app.middleware.auth import JWT_SECRET_KEY, JWT_ALGORITHM
    
    payload = {
        "user_id": "admin-id",
        "email": "admin@example.com",
        "role": "admin"
    }
    
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token


@pytest.fixture
def expired_jwt_token():
    """Fixture for expired JWT token."""
    import jwt
    from datetime import datetime, timedelta
    from app.middleware.auth import JWT_SECRET_KEY, JWT_ALGORITHM
    
    payload = {
        "user_id": "test-id",
        "email": "test@example.com",
        "exp": datetime.utcnow() - timedelta(hours=1)  # Expired 1 hour ago
    }
    
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token


"""
Pytest configuration and fixtures for tests.
"""
import pytest
import sys
from pathlib import Path

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir.parent))


@pytest.fixture
def valid_user_data():
    """Fixture providing valid user creation data."""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "SecurePass123",
        "first_name": "John",
        "last_name": "Doe",
        "role": "customer"
    }


@pytest.fixture
def valid_vendor_data():
    """Fixture providing valid vendor creation data."""
    return {
        "email": "vendor@example.com",
        "username": "vendoruser",
        "password": "SecurePass123",
        "first_name": "Jane",
        "last_name": "Smith",
        "role": "vendor",
        "phone": "+84901234567"
    }


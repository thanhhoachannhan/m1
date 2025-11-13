"""Pytest configuration for Order Service tests."""
import pytest
import sys
from pathlib import Path
from decimal import Decimal
from uuid import uuid4

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir.parent))


@pytest.fixture
def customer_id():
    """Fixture for customer ID."""
    return uuid4()


@pytest.fixture
def vendor_id():
    """Fixture for vendor ID."""
    return uuid4()


@pytest.fixture
def product_id():
    """Fixture for product ID."""
    return uuid4()


@pytest.fixture
def valid_address():
    """Fixture for valid address."""
    from app.domain.value_objects.address import Address
    return Address(
        full_name="Nguyen Van A",
        phone="0901234567",
        address_line1="123 Le Loi Street",
        city="Ho Chi Minh City",
        district="District 1",
        ward="Ward 1"
    )


@pytest.fixture
def valid_money():
    """Fixture for Money object."""
    from app.domain.value_objects.money import Money
    return Money(amount=Decimal("100000"))


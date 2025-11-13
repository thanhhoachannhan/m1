"""
Pytest configuration and fixtures for Product Service tests.
"""
import pytest
import sys
from pathlib import Path
from decimal import Decimal

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir.parent))


@pytest.fixture
def valid_price():
    """Fixture for valid Money object."""
    from app.domain.value_objects.money import Money
    return Money(amount=Decimal("100000"))  # 100,000 VND


@pytest.fixture
def valid_sku():
    """Fixture for valid SKU."""
    return "PROD-001-BLK"


@pytest.fixture
def valid_inventory():
    """Fixture for valid inventory."""
    return 100


@pytest.fixture
def valid_dimensions():
    """Fixture for valid dimensions."""
    return {
        "length": Decimal("30.5"),
        "width": Decimal("20.0"),
        "height": Decimal("5.0")
    }


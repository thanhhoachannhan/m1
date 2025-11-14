"""Pytest configuration for Notification Service tests."""
import pytest
import sys
from pathlib import Path

# Add app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir.parent))


@pytest.fixture
def mock_email_service(mocker):
    """Mock EmailService for testing."""
    from app.services.email_service import EmailService
    email_service = EmailService(mock_mode=True)
    
    # Mock send_email method
    mocker.patch.object(email_service, 'send_email')
    
    return email_service


@pytest.fixture
def sample_order_created_event():
    """Sample order.created event."""
    return {
        'event_type': 'order.created',
        'event_id': '123e4567-e89b-12d3-a456-426614174000',
        'timestamp': '2024-01-15T10:30:00',
        'data': {
            'order_id': '456e7890-e89b-12d3-a456-426614174001',
            'order_number': 'ORD-20240115-001',
            'customer_email': 'customer@example.com',
            'total_amount': '250000'
        }
    }


@pytest.fixture
def sample_order_shipped_event():
    """Sample order.shipped event."""
    return {
        'event_type': 'order.shipped',
        'data': {
            'order_number': 'ORD-20240115-001',
            'customer_email': 'customer@example.com',
            'tracking_number': 'TRACK-123456'
        }
    }


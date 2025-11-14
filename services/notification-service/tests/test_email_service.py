"""Unit tests for Email Service"""
import pytest

from app.services.email_service import EmailService


class TestEmailService:
    """Tests for EmailService."""
    
    def test_create_email_service(self):
        """Test creating email service."""
        service = EmailService(mock_mode=True)
        assert service.mock_mode is True
        assert service.from_email == "noreply@ecommerce.com"
    
    def test_send_email_in_mock_mode(self):
        """Test sending email in mock mode."""
        service = EmailService(mock_mode=True)
        
        # In mock mode, should not raise exception
        service.send_email(
            to_email="test@example.com",
            subject="Test Subject",
            html_content="<p>Test</p>"
        )
        
        # No exception = success
        assert service.mock_mode is True
    
    def test_send_order_confirmation(self):
        """Test sending order confirmation email."""
        service = EmailService(mock_mode=True)
        
        data = {
            'order_number': 'ORD-001',
            'total_amount': '250000'
        }
        
        # Should not raise exception
        service.send_order_confirmation('customer@example.com', data)
    
    def test_send_shipping_notification(self):
        """Test sending shipping notification."""
        service = EmailService(mock_mode=True)
        
        data = {
            'order_number': 'ORD-001',
            'tracking_number': 'TRACK-123'
        }
        
        service.send_shipping_notification('customer@example.com', data)
    
    def test_send_delivery_confirmation(self):
        """Test sending delivery confirmation."""
        service = EmailService(mock_mode=True)
        
        data = {
            'order_number': 'ORD-001'
        }
        
        service.send_delivery_confirmation('customer@example.com', data)
    
    def test_send_payment_confirmation(self):
        """Test sending payment confirmation."""
        service = EmailService(mock_mode=True)
        
        data = {
            'order_number': 'ORD-001',
            'amount': '500000'
        }
        
        service.send_payment_confirmation('customer@example.com', data)
    
    def test_template_rendering(self):
        """Test that templates can be rendered."""
        service = EmailService(mock_mode=True)
        
        template = service.jinja_env.get_template('order_confirmation.html')
        html = template.render(order_number='ORD-TEST', total_amount='100000')
        
        assert 'ORD-TEST' in html
        assert '100000' in html


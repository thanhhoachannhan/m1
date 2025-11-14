"""Unit tests for Event Handlers"""
import pytest

from app.events.handlers import EventHandlers


class TestEventHandlers:
    """Tests for event handlers."""
    
    def test_handle_order_created(
        self, mock_email_service, sample_order_created_event
    ):
        """Test handling order.created event."""
        handlers = EventHandlers(mock_email_service)
        
        # Handle event
        handlers.handle_order_created(sample_order_created_event)
        
        # Verify email sent
        mock_email_service.send_email.assert_called_once()
        call_args = mock_email_service.send_email.call_args
        
        assert 'customer@example.com' in str(call_args)
        assert 'ORD-20240115-001' in str(call_args)
    
    def test_handle_order_shipped(
        self, mock_email_service, sample_order_shipped_event
    ):
        """Test handling order.shipped event."""
        handlers = EventHandlers(mock_email_service)
        
        # Handle event
        handlers.handle_order_shipped(sample_order_shipped_event)
        
        # Verify email sent
        mock_email_service.send_email.assert_called_once()
        call_args = mock_email_service.send_email.call_args
        
        assert 'customer@example.com' in str(call_args)
        assert 'TRACK-123456' in str(call_args) or 'ORD-20240115-001' in str(call_args)
    
    def test_handle_order_delivered(self, mock_email_service):
        """Test handling order.delivered event."""
        handlers = EventHandlers(mock_email_service)
        
        event = {
            'event_type': 'order.delivered',
            'data': {
                'order_number': 'ORD-001',
                'customer_email': 'test@example.com'
            }
        }
        
        handlers.handle_order_delivered(event)
        
        # Verify email sent
        mock_email_service.send_email.assert_called_once()
    
    def test_handle_payment_completed(self, mock_email_service):
        """Test handling payment.completed event."""
        handlers = EventHandlers(mock_email_service)
        
        event = {
            'event_type': 'payment.completed',
            'data': {
                'order_number': 'ORD-002',
                'customer_email': 'test@example.com',
                'amount': '500000'
            }
        }
        
        handlers.handle_payment_completed(event)
        
        # Verify email sent
        mock_email_service.send_email.assert_called_once()


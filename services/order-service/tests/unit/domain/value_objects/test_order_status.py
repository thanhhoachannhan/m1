"""Unit tests for OrderStatus Value Object"""
import pytest

from app.domain.value_objects.order_status import OrderStatus, OrderStatusEnum


class TestOrderStatusValueObject:
    """Tests for OrderStatus."""
    
    def test_create_pending_status(self):
        """Test creating pending status."""
        status = OrderStatus(OrderStatusEnum.PENDING)
        assert status.value == OrderStatusEnum.PENDING
        assert status.is_pending() is True
    
    def test_create_confirmed_status(self):
        """Test creating confirmed status."""
        status = OrderStatus(OrderStatusEnum.CONFIRMED)
        assert status.is_confirmed() is True
    
    def test_pending_can_transition_to_confirmed(self):
        """Test valid transition: pending → confirmed."""
        pending = OrderStatus(OrderStatusEnum.PENDING)
        confirmed = OrderStatus(OrderStatusEnum.CONFIRMED)
        
        assert pending.can_transition_to(confirmed) is True
    
    def test_pending_can_transition_to_cancelled(self):
        """Test valid transition: pending → cancelled."""
        pending = OrderStatus(OrderStatusEnum.PENDING)
        cancelled = OrderStatus(OrderStatusEnum.CANCELLED)
        
        assert pending.can_transition_to(cancelled) is True
    
    def test_confirmed_can_transition_to_processing(self):
        """Test valid transition: confirmed → processing."""
        confirmed = OrderStatus(OrderStatusEnum.CONFIRMED)
        processing = OrderStatus(OrderStatusEnum.PROCESSING)
        
        assert confirmed.can_transition_to(processing) is True
    
    def test_pending_cannot_transition_to_delivered(self):
        """Test invalid transition: pending → delivered."""
        pending = OrderStatus(OrderStatusEnum.PENDING)
        delivered = OrderStatus(OrderStatusEnum.DELIVERED)
        
        assert pending.can_transition_to(delivered) is False
    
    def test_cancelled_is_final(self):
        """Test that cancelled is final status."""
        cancelled = OrderStatus(OrderStatusEnum.CANCELLED)
        assert cancelled.is_final() is True
    
    def test_delivered_is_final(self):
        """Test that delivered is final status."""
        delivered = OrderStatus(OrderStatusEnum.DELIVERED)
        assert delivered.is_final() is True
    
    def test_pending_is_not_final(self):
        """Test that pending is not final."""
        pending = OrderStatus(OrderStatusEnum.PENDING)
        assert pending.is_final() is False
    
    def test_cancelled_cannot_transition_to_anything(self):
        """Test that cancelled cannot transition."""
        cancelled = OrderStatus(OrderStatusEnum.CANCELLED)
        confirmed = OrderStatus(OrderStatusEnum.CONFIRMED)
        
        assert cancelled.can_transition_to(confirmed) is False
    
    def test_string_representation(self):
        """Test status string representation."""
        status = OrderStatus(OrderStatusEnum.PENDING)
        assert str(status) == "pending"


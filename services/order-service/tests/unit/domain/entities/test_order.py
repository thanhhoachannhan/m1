"""Unit tests for Order Entity"""
import pytest
from uuid import uuid4
from decimal import Decimal

from app.domain.entities.order import Order, TAX_RATE, SHIPPING_FEE, FREE_SHIPPING_THRESHOLD
from app.domain.entities.order_item import OrderItem
from app.domain.value_objects.money import Money
from app.domain.value_objects.address import Address
from app.domain.value_objects.order_status import OrderStatus, OrderStatusEnum


class TestOrderEntity:
    """Tests for Order Aggregate Root."""
    
    @pytest.fixture
    def sample_address(self):
        """Sample shipping address."""
        return Address(
            full_name="John Doe",
            phone="0901234567",
            address_line1="123 Test St",
            city="Hanoi",
            district="Ba Dinh",
            ward="Ward 1"
        )
    
    def test_create_order(self, sample_address):
        """Test creating an order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-20240115-001",
            shipping_address=sample_address
        )
        
        assert order.order_number == "ORD-20240115-001"
        assert order.status.is_pending() is True
        assert len(order.items) == 0
        assert order.subtotal.amount == Decimal("0")
    
    def test_add_item_to_order(self, sample_address):
        """Test adding an item to order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-20240115-001",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Test Product",
            product_sku="TEST-001",
            quantity=2,
            unit_price=Money(Decimal("100000"))
        )
        
        assert len(order.items) == 1
        assert order.items[0].quantity == 2
        assert order.items[0].unit_price.amount == Decimal("100000")
    
    def test_calculate_subtotal(self, sample_address):
        """Test subtotal calculation."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-001",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product 1",
            product_sku="P1",
            quantity=2,
            unit_price=Money(Decimal("50000"))
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product 2",
            product_sku="P2",
            quantity=3,
            unit_price=Money(Decimal("100000"))
        )
        
        # Subtotal = (2 * 50000) + (3 * 100000) = 100000 + 300000 = 400000
        assert order.subtotal.amount == Decimal("400000")
    
    def test_calculate_tax_10_percent(self, sample_address):
        """Test tax calculation (10% VAT)."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-002",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        # Tax = 100000 * 0.10 = 10000
        assert order.tax_amount.amount == Decimal("10000.00")
    
    def test_free_shipping_when_subtotal_over_500k(self, sample_address):
        """Test free shipping for orders >= 500k."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-003",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Expensive Product",
            product_sku="EXP-001",
            quantity=1,
            unit_price=Money(Decimal("600000"))
        )
        
        # Subtotal >= 500k → Free shipping
        assert order.subtotal.amount >= FREE_SHIPPING_THRESHOLD
        assert order.shipping_amount.amount == Decimal("0")
    
    def test_shipping_fee_when_subtotal_under_500k(self, sample_address):
        """Test shipping fee for orders < 500k."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-004",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Cheap Product",
            product_sku="CHEAP-001",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        # Subtotal < 500k → Shipping = 30k
        assert order.subtotal.amount < FREE_SHIPPING_THRESHOLD
        assert order.shipping_amount.amount == SHIPPING_FEE
    
    def test_calculate_total_amount(self, sample_address):
        """Test total amount calculation."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-005",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("200000"))
        )
        
        # Subtotal = 200000
        # Tax = 200000 * 0.10 = 20000
        # Shipping = 30000 (< 500k)
        # Total = 200000 + 20000 + 30000 = 250000
        assert order.subtotal.amount == Decimal("200000")
        assert order.tax_amount.amount == Decimal("20000.00")
        assert order.shipping_amount.amount == Decimal("30000")
        assert order.total_amount.amount == Decimal("250000.00")
    
    def test_confirm_order(self, sample_address):
        """Test confirming an order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-006",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        order.confirm()
        
        assert order.status.is_confirmed() is True
    
    def test_cannot_confirm_empty_order(self, sample_address):
        """Test that empty order cannot be confirmed."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-007",
            shipping_address=sample_address
        )
        
        with pytest.raises(ValueError, match="Cannot confirm order with no items"):
            order.confirm()
    
    def test_cancel_order(self, sample_address):
        """Test cancelling an order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-008",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        order.cancel(reason="Customer requested")
        
        assert order.status.is_cancelled() is True
        assert "Customer requested" in order.notes
    
    def test_cannot_add_items_to_confirmed_order(self, sample_address):
        """Test that items cannot be added to confirmed order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-009",
            shipping_address=sample_address
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        order.confirm()
        
        with pytest.raises(ValueError, match="Cannot add items to non-pending order"):
            order.add_item(
                product_id=uuid4(),
                vendor_id=uuid4(),
                product_name="Product 2",
                product_sku="P2",
                quantity=1,
                unit_price=Money(Decimal("50000"))
            )
    
    def test_get_vendor_ids(self, sample_address):
        """Test getting unique vendor IDs."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-010",
            shipping_address=sample_address
        )
        
        vendor1 = uuid4()
        vendor2 = uuid4()
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=vendor1,
            product_name="Product 1",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=vendor2,
            product_name="Product 2",
            product_sku="P2",
            quantity=1,
            unit_price=Money(Decimal("50000"))
        )
        
        order.add_item(
            product_id=uuid4(),
            vendor_id=vendor1,  # Same vendor as first item
            product_name="Product 3",
            product_sku="P3",
            quantity=1,
            unit_price=Money(Decimal("75000"))
        )
        
        vendor_ids = order.get_vendor_ids()
        assert len(vendor_ids) == 2
        assert vendor1 in vendor_ids
        assert vendor2 in vendor_ids
    
    def test_remove_item_from_order(self, sample_address):
        """Test removing item from order."""
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-011",
            shipping_address=sample_address
        )
        
        product_id = uuid4()
        
        order.add_item(
            product_id=product_id,
            vendor_id=uuid4(),
            product_name="Product",
            product_sku="P1",
            quantity=1,
            unit_price=Money(Decimal("100000"))
        )
        
        assert len(order.items) == 1
        
        order.remove_item(product_id)
        
        assert len(order.items) == 0
        assert order.subtotal.amount == Decimal("0")


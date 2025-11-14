"""Unit tests for CreateOrderUseCase"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4
from decimal import Decimal

from app.application.use_cases.create_order import (
    CreateOrderUseCase,
    CreateOrderCommand,
    OrderItemData
)
from app.domain.entities.order import Order
from app.domain.value_objects.address import Address
from app.domain.exceptions.order_exceptions import EmptyOrderException


class TestCreateOrderUseCase:
    """Tests for CreateOrderUseCase."""
    
    @pytest.fixture
    def mock_order_repo(self):
        return Mock()
    
    @pytest.fixture
    def use_case(self, mock_order_repo):
        return CreateOrderUseCase(mock_order_repo)
    
    @pytest.fixture
    def sample_address_dict(self):
        return {
            "full_name": "John Doe",
            "phone": "0901234567",
            "address_line1": "123 Test St",
            "city": "Hanoi",
            "district": "Ba Dinh",
            "ward": "Ward 1"
        }
    
    @pytest.mark.asyncio
    async def test_create_order_success(
        self, use_case, mock_order_repo, sample_address_dict
    ):
        """Test successful order creation."""
        customer_id = uuid4()
        
        # Mock order number generation
        mock_order_repo.count_orders_today = AsyncMock(return_value=0)
        
        # Mock save - will be called AFTER items added
        def save_side_effect(order):
            # Return the order with items
            return order
        
        mock_order_repo.save = AsyncMock(side_effect=save_side_effect)
        
        # Execute
        command = CreateOrderCommand(
            customer_id=customer_id,
            items=[
                OrderItemData(
                    product_id=uuid4(),
                    vendor_id=uuid4(),
                    product_name="Test Product",
                    product_sku="TEST-001",
                    quantity=2,
                    unit_price=Decimal("100000")
                )
            ],
            shipping_address=sample_address_dict,
            payment_method="cod"
        )
        
        result = await use_case.execute(command)
        
        # Assert
        assert result.order_number.startswith("ORD-")
        assert result.items_count == 1
        assert result.subtotal == Decimal("200000.00")  # 100000 * 2
        mock_order_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_order_empty_items_raises_exception(
        self, use_case, sample_address_dict
    ):
        """Test creating order with no items raises exception."""
        command = CreateOrderCommand(
            customer_id=uuid4(),
            items=[],
            shipping_address=sample_address_dict
        )
        
        with pytest.raises(EmptyOrderException):
            await use_case.execute(command)
    
    @pytest.mark.asyncio
    async def test_generate_order_number_format(
        self, use_case, mock_order_repo, sample_address_dict
    ):
        """Test order number format."""
        mock_order_repo.count_orders_today = AsyncMock(return_value=5)
        
        order = Order.create(
            customer_id=uuid4(),
            order_number="ORD-20240115-006",
            shipping_address=Address.from_dict(sample_address_dict)
        )
        mock_order_repo.save = AsyncMock(return_value=order)
        
        command = CreateOrderCommand(
            customer_id=uuid4(),
            items=[
                OrderItemData(
                    product_id=uuid4(),
                    vendor_id=uuid4(),
                    product_name="Product",
                    product_sku="P1",
                    quantity=1,
                    unit_price=Decimal("50000")
                )
            ],
            shipping_address=sample_address_dict
        )
        
        result = await use_case.execute(command)
        
        # Order number should have format: ORD-YYYYMMDD-XXX
        assert result.order_number.startswith("ORD-")
        parts = result.order_number.split("-")
        assert len(parts) == 3
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 3  # Sequence number


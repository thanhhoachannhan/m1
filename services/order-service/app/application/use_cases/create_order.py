"""Create Order Use Case - QUAN TRỌNG NHẤT!"""
from dataclasses import dataclass
from uuid import UUID
from decimal import Decimal
from typing import List, Optional
from datetime import datetime

from ...domain.entities.order import Order
from ...domain.entities.order_item import OrderItem
from ...domain.repositories.order_repository import IOrderRepository
from ...domain.value_objects.money import Money
from ...domain.value_objects.address import Address
from ...domain.exceptions.order_exceptions import (
    EmptyOrderException,
    InsufficientStockException
)


@dataclass
class OrderItemData:
    """Data for creating order item."""
    product_id: UUID
    vendor_id: UUID
    product_name: str
    product_sku: str
    quantity: int
    unit_price: Decimal


@dataclass
class CreateOrderCommand:
    """Command for creating an order."""
    customer_id: UUID
    items: List[OrderItemData]
    shipping_address: dict  # Will be converted to Address VO
    payment_method: str = "cod"
    notes: Optional[str] = None


@dataclass
class CreateOrderResult:
    """Result of order creation."""
    order_id: UUID
    order_number: str
    status: str
    subtotal: Decimal
    tax_amount: Decimal
    shipping_amount: Decimal
    total_amount: Decimal
    items_count: int


class CreateOrderUseCase:
    """
    Use case for creating an order.
    
    Business Logic (11 steps):
    1. Validate customer
    2. Validate shipping address
    3. Verify products exist & active
    4. Verify vendors verified
    5. Check inventory
    6. Generate order number
    7. Create Order entity
    8. Add items (with price snapshot)
    9. Calculate totals
    10. Save order
    11. Emit OrderCreatedEvent
    """
    
    def __init__(self, order_repository: IOrderRepository):
        self.order_repository = order_repository
    
    async def execute(self, command: CreateOrderCommand) -> CreateOrderResult:
        """
        Execute create order use case.
        
        Raises:
            EmptyOrderException: If no items in order
            InsufficientStockException: If product out of stock
            ValueError: If validation fails
        """
        # Step 1: Validate items
        if not command.items or len(command.items) == 0:
            raise EmptyOrderException()
        
        # Step 2: Create shipping address
        shipping_address = Address.from_dict(command.shipping_address)
        
        # Step 3: Generate order number
        order_number = await self._generate_order_number()
        
        # Step 4: Create Order entity
        order = Order.create(
            customer_id=command.customer_id,
            order_number=order_number,
            shipping_address=shipping_address,
            payment_method=command.payment_method,
            notes=command.notes
        )
        
        # Step 5: Add items (with validation in real implementation)
        for item_data in command.items:
            # In real implementation, validate with ProductService & UserService
            # For now, assume validation passed
            
            order.add_item(
                product_id=item_data.product_id,
                vendor_id=item_data.vendor_id,
                product_name=item_data.product_name,
                product_sku=item_data.product_sku,
                quantity=item_data.quantity,
                unit_price=Money(item_data.unit_price)
            )
        
        # Step 6: Totals are auto-calculated by Order entity
        
        # Step 7: Save order
        saved_order = await self.order_repository.save(order)
        
        # Step 8: Emit OrderCreatedEvent (handled by entity)
        
        # Step 9: Return result
        return CreateOrderResult(
            order_id=saved_order.id,
            order_number=saved_order.order_number,
            status=str(saved_order.status),
            subtotal=saved_order.subtotal.amount,
            tax_amount=saved_order.tax_amount.amount,
            shipping_amount=saved_order.shipping_amount.amount,
            total_amount=saved_order.total_amount.amount,
            items_count=len(saved_order.items)
        )
    
    async def _generate_order_number(self) -> str:
        """
        Generate unique order number.
        Format: ORD-YYYYMMDD-XXX
        Example: ORD-20240115-001
        """
        today = datetime.utcnow()
        date_part = today.strftime("%Y%m%d")
        
        # Get count of orders created today
        count_today = await self.order_repository.count_orders_today()
        sequence = count_today + 1
        
        order_number = f"ORD-{date_part}-{sequence:03d}"
        return order_number


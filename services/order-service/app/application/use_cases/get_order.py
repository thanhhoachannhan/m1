"""Get Order Use Case"""
from dataclasses import dataclass
from uuid import UUID
from decimal import Decimal
from typing import Optional, List

from ...domain.repositories.order_repository import IOrderRepository
from ...domain.exceptions.order_exceptions import OrderNotFoundException


@dataclass
class GetOrderQuery:
    """Query for getting order."""
    order_id: Optional[UUID] = None
    order_number: Optional[str] = None


@dataclass
class OrderItemResult:
    """Order item result."""
    product_id: UUID
    vendor_id: UUID
    product_name: str
    product_sku: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal


@dataclass
class GetOrderResult:
    """Result of get order query."""
    order_id: UUID
    order_number: str
    customer_id: UUID
    status: str
    subtotal: Decimal
    tax_amount: Decimal
    shipping_amount: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    payment_method: str
    payment_status: str
    shipping_address: dict
    items: List[OrderItemResult]
    notes: Optional[str]
    created_at: str


class GetOrderUseCase:
    """Use case for retrieving order."""
    
    def __init__(self, order_repository: IOrderRepository):
        self.order_repository = order_repository
    
    async def execute(self, query: GetOrderQuery) -> GetOrderResult:
        """Execute get order use case."""
        # Find order
        order = None
        if query.order_id:
            order = await self.order_repository.find_by_id(query.order_id)
        elif query.order_number:
            order = await self.order_repository.find_by_order_number(query.order_number)
        
        if not order:
            raise OrderNotFoundException(str(query.order_id or query.order_number))
        
        # Map items
        items_result = [
            OrderItemResult(
                product_id=item.product_id,
                vendor_id=item.vendor_id,
                product_name=item.product_name,
                product_sku=item.product_sku,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                total_price=item.total_price.amount
            )
            for item in order.items
        ]
        
        # Map to result
        return GetOrderResult(
            order_id=order.id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            status=str(order.status),
            subtotal=order.subtotal.amount,
            tax_amount=order.tax_amount.amount,
            shipping_amount=order.shipping_amount.amount,
            discount_amount=order.discount_amount.amount,
            total_amount=order.total_amount.amount,
            payment_method=order.payment_method,
            payment_status=order.payment_status,
            shipping_address=order.shipping_address.to_dict(),
            items=items_result,
            notes=order.notes,
            created_at=order.created_at.isoformat()
        )


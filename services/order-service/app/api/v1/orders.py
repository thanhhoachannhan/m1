"""Order API Endpoints"""
from uuid import UUID
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.order_repository_impl import OrderRepositoryImpl
from ...application.use_cases.create_order import (
    CreateOrderUseCase,
    CreateOrderCommand,
    OrderItemData
)
from ...application.use_cases.get_order import GetOrderUseCase, GetOrderQuery
from ...application.use_cases.update_order_status import (
    UpdateOrderStatusUseCase,
    UpdateOrderStatusCommand
)
from ...domain.exceptions.order_exceptions import OrderNotFoundException, EmptyOrderException

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])


# DTOs
class OrderItemRequest(BaseModel):
    product_id: UUID
    vendor_id: UUID
    product_name: str
    product_sku: str
    quantity: int
    unit_price: Decimal


class CreateOrderRequest(BaseModel):
    customer_id: UUID
    items: List[OrderItemRequest]
    shipping_address: dict
    payment_method: str = "cod"
    notes: Optional[str] = None


class OrderItemResponse(BaseModel):
    product_id: UUID
    vendor_id: UUID
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal


class OrderResponse(BaseModel):
    order_id: UUID
    order_number: str
    customer_id: UUID
    status: str
    subtotal: Decimal
    tax_amount: Decimal
    shipping_amount: Decimal
    total_amount: Decimal
    items_count: int
    items: List[OrderItemResponse]
    payment_method: str
    shipping_address: dict


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=OrderResponse)
async def create_order(
    request: CreateOrderRequest,
    db: AsyncSession = Depends(get_db)
):
    """Create a new order."""
    try:
        order_repo = OrderRepositoryImpl(db)
        use_case = CreateOrderUseCase(order_repo)
        
        # Convert request items to command
        items_data = [
            OrderItemData(
                product_id=item.product_id,
                vendor_id=item.vendor_id,
                product_name=item.product_name,
                product_sku=item.product_sku,
                quantity=item.quantity,
                unit_price=item.unit_price
            )
            for item in request.items
        ]
        
        command = CreateOrderCommand(
            customer_id=request.customer_id,
            items=items_data,
            shipping_address=request.shipping_address,
            payment_method=request.payment_method,
            notes=request.notes
        )
        
        result = await use_case.execute(command)
        
        # Get full order
        get_use_case = GetOrderUseCase(order_repo)
        order = await get_use_case.execute(GetOrderQuery(order_id=result.order_id))
        
        return OrderResponse(
            order_id=order.order_id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            status=order.status,
            subtotal=order.subtotal,
            tax_amount=order.tax_amount,
            shipping_amount=order.shipping_amount,
            total_amount=order.total_amount,
            items_count=len(order.items),
            items=[
                OrderItemResponse(
                    product_id=item.product_id,
                    vendor_id=item.vendor_id,
                    product_name=item.product_name,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total_price=item.total_price
                )
                for item in order.items
            ],
            payment_method=order.payment_method,
            shipping_address=order.shipping_address
        )
    except EmptyOrderException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get order by ID."""
    try:
        order_repo = OrderRepositoryImpl(db)
        use_case = GetOrderUseCase(order_repo)
        order = await use_case.execute(GetOrderQuery(order_id=order_id))
        
        return OrderResponse(
            order_id=order.order_id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            status=order.status,
            subtotal=order.subtotal,
            tax_amount=order.tax_amount,
            shipping_amount=order.shipping_amount,
            total_amount=order.total_amount,
            items_count=len(order.items),
            items=[
                OrderItemResponse(
                    product_id=item.product_id,
                    vendor_id=item.vendor_id,
                    product_name=item.product_name,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total_price=item.total_price
                )
                for item in order.items
            ],
            payment_method=order.payment_method,
            shipping_address=order.shipping_address
        )
    except OrderNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")


@router.get("/customer/{customer_id}", response_model=List[OrderResponse])
async def list_customer_orders(
    customer_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """List orders by customer."""
    order_repo = OrderRepositoryImpl(db)
    orders = await order_repo.find_by_customer(customer_id, skip, limit)
    
    return [
        OrderResponse(
            order_id=order.id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            status=str(order.status),
            subtotal=order.subtotal.amount,
            tax_amount=order.tax_amount.amount,
            shipping_amount=order.shipping_amount.amount,
            total_amount=order.total_amount.amount,
            items_count=len(order.items),
            items=[
                OrderItemResponse(
                    product_id=item.product_id,
                    vendor_id=item.vendor_id,
                    product_name=item.product_name,
                    quantity=item.quantity,
                    unit_price=item.unit_price.amount,
                    total_price=item.total_price.amount
                )
                for item in order.items
            ],
            payment_method=order.payment_method,
            shipping_address=order.shipping_address.to_dict()
        )
        for order in orders
    ]


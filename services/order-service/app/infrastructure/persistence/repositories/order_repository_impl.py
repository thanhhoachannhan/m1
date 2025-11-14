"""Order Repository Implementation"""
from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import datetime, date
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ....domain.entities.order import Order
from ....domain.entities.order_item import OrderItem
from ....domain.repositories.order_repository import IOrderRepository
from ....domain.value_objects.money import Money
from ....domain.value_objects.address import Address
from ....domain.value_objects.order_status import OrderStatus, OrderStatusEnum
from ..models.order_model import OrderModel, OrderItemModel


class OrderRepositoryImpl(IOrderRepository):
    """Implementation of IOrderRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, order: Order) -> Order:
        """Save order."""
        existing = await self.session.get(OrderModel, order.id)
        
        if existing:
            self._update_model_from_entity(existing, order)
            model = existing
        else:
            model = self._entity_to_model(order)
            self.session.add(model)
        
        await self.session.flush()
        await self.session.refresh(model, ["items"])
        return self._model_to_entity(model)
    
    async def find_by_id(self, order_id: UUID) -> Optional[Order]:
        """Find order by ID."""
        stmt = select(OrderModel).options(selectinload(OrderModel.items)).where(OrderModel.id == order_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def find_by_order_number(self, order_number: str) -> Optional[Order]:
        """Find order by order number."""
        stmt = select(OrderModel).options(selectinload(OrderModel.items)).where(
            OrderModel.order_number == order_number
        )
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def exists_by_order_number(self, order_number: str) -> bool:
        """Check if order number exists."""
        stmt = select(OrderModel.id).where(OrderModel.order_number == order_number)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    async def find_by_customer(
        self, customer_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Order]:
        """Find orders by customer."""
        stmt = select(OrderModel).options(selectinload(OrderModel.items)).where(
            OrderModel.customer_id == customer_id
        ).order_by(OrderModel.created_at.desc()).limit(limit).offset(skip)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def find_by_vendor(
        self, vendor_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Order]:
        """Find orders containing items from vendor."""
        stmt = select(OrderModel).options(selectinload(OrderModel.items)).join(
            OrderItemModel
        ).where(
            OrderItemModel.vendor_id == vendor_id
        ).order_by(OrderModel.created_at.desc()).limit(limit).offset(skip)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.unique().scalars().all()]
    
    async def find_by_status(
        self, status: str, skip: int = 0, limit: int = 100
    ) -> List[Order]:
        """Find orders by status."""
        stmt = select(OrderModel).options(selectinload(OrderModel.items)).where(
            OrderModel.status == status
        ).order_by(OrderModel.created_at.desc()).limit(limit).offset(skip)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def count_orders_today(self) -> int:
        """Count orders created today."""
        today = date.today()
        stmt = select(func.count(OrderModel.id)).where(
            func.date(OrderModel.created_at) == today
        )
        result = await self.session.execute(stmt)
        return result.scalar() or 0
    
    async def delete(self, order_id: UUID) -> None:
        """Delete order."""
        model = await self.session.get(OrderModel, order_id)
        if model:
            await self.session.delete(model)
            await self.session.flush()
    
    def _entity_to_model(self, order: Order) -> OrderModel:
        """Convert Entity to Model."""
        model = OrderModel(
            id=order.id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            status=str(order.status),
            subtotal=order.subtotal.amount,
            tax_amount=order.tax_amount.amount,
            shipping_amount=order.shipping_amount.amount,
            discount_amount=order.discount_amount.amount,
            total_amount=order.total_amount.amount,
            shipping_address=order.shipping_address.to_dict(),
            billing_address=order.billing_address.to_dict() if order.billing_address else None,
            payment_method=order.payment_method,
            payment_status=order.payment_status,
            notes=order.notes,
            created_at=order.created_at,
            updated_at=order.updated_at
        )
        
        # Add items
        for item in order.items:
            model.items.append(OrderItemModel(
                id=item.id,
                product_id=item.product_id,
                vendor_id=item.vendor_id,
                product_name=item.product_name,
                product_sku=item.product_sku,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                total_price=item.total_price.amount
            ))
        
        return model
    
    def _update_model_from_entity(self, model: OrderModel, order: Order) -> None:
        """Update Model from Entity."""
        model.status = str(order.status)
        model.subtotal = order.subtotal.amount
        model.tax_amount = order.tax_amount.amount
        model.shipping_amount = order.shipping_amount.amount
        model.discount_amount = order.discount_amount.amount
        model.total_amount = order.total_amount.amount
        model.payment_status = order.payment_status
        model.notes = order.notes
        model.updated_at = order.updated_at
        
        # Update items
        model.items.clear()
        for item in order.items:
            model.items.append(OrderItemModel(
                id=item.id,
                product_id=item.product_id,
                vendor_id=item.vendor_id,
                product_name=item.product_name,
                product_sku=item.product_sku,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                total_price=item.total_price.amount
            ))
    
    def _model_to_entity(self, model: OrderModel) -> Order:
        """Convert Model to Entity."""
        shipping_address = Address.from_dict(model.shipping_address)
        billing_address = Address.from_dict(model.billing_address) if model.billing_address else None
        
        order = Order(
            id=model.id,
            order_number=model.order_number,
            customer_id=model.customer_id,
            status=OrderStatus(OrderStatusEnum(model.status)),
            shipping_address=shipping_address,
            billing_address=billing_address,
            payment_method=model.payment_method,
            payment_status=model.payment_status,
            subtotal=Money(Decimal(str(model.subtotal))),
            tax_amount=Money(Decimal(str(model.tax_amount))),
            shipping_amount=Money(Decimal(str(model.shipping_amount))),
            discount_amount=Money(Decimal(str(model.discount_amount))),
            total_amount=Money(Decimal(str(model.total_amount))),
            notes=model.notes,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
        
        # Add items
        for item_model in model.items:
            item = OrderItem(
                product_id=item_model.product_id,
                vendor_id=item_model.vendor_id,
                product_name=item_model.product_name,
                product_sku=item_model.product_sku,
                quantity=item_model.quantity,
                unit_price=Money(Decimal(str(item_model.unit_price))),
                id=item_model.id,
                order_id=item_model.order_id,
                total_price=Money(Decimal(str(item_model.total_price)))
            )
            order.items.append(item)
        
        return order


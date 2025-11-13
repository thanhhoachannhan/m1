"""Order Entity - Aggregate Root"""
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from decimal import Decimal
from typing import List, Optional

from ..value_objects.money import Money
from ..value_objects.address import Address
from ..value_objects.order_status import OrderStatus, OrderStatusEnum
from .order_item import OrderItem


# Business constants
TAX_RATE = Decimal("0.10")  # 10% VAT
SHIPPING_FEE = Decimal("30000")  # 30k VND
FREE_SHIPPING_THRESHOLD = Decimal("500000")  # 500k VND


@dataclass
class Order:
    """
    Order Aggregate Root.
    
    Business Rules:
    - Order number must be unique (ORD-YYYYMMDD-XXX)
    - Subtotal = Sum of all item totals
    - Tax = Subtotal * 10%
    - Shipping = 30k VND (free if subtotal >= 500k)
    - Total = Subtotal + Tax + Shipping - Discount
    - Status transitions must follow rules
    - Cannot modify confirmed/completed orders
    """
    id: UUID = field(default_factory=uuid4)
    order_number: str = ""
    customer_id: UUID = None
    status: OrderStatus = field(default_factory=lambda: OrderStatus(OrderStatusEnum.PENDING))
    items: List[OrderItem] = field(default_factory=list)
    shipping_address: Address = None
    billing_address: Optional[Address] = None
    payment_method: str = "cod"  # cod, card, bank_transfer
    payment_status: str = "pending"  # pending, paid, failed
    subtotal: Money = field(default_factory=lambda: Money(Decimal("0")))
    tax_amount: Money = field(default_factory=lambda: Money(Decimal("0")))
    shipping_amount: Money = field(default_factory=lambda: Money(Decimal("0")))
    discount_amount: Money = field(default_factory=lambda: Money(Decimal("0")))
    total_amount: Money = field(default_factory=lambda: Money(Decimal("0")))
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    _events: List = field(default_factory=list, repr=False, compare=False)
    
    def __post_init__(self):
        if self.billing_address is None:
            # Default billing address = shipping address
            object.__setattr__(self, 'billing_address', self.shipping_address)
    
    @classmethod
    def create(
        cls,
        customer_id: UUID,
        order_number: str,
        shipping_address: Address,
        payment_method: str = "cod",
        notes: Optional[str] = None
    ) -> 'Order':
        """Factory method to create a new Order."""
        if not order_number:
            raise ValueError("Order number is required.")
        
        if payment_method not in ["cod", "card", "bank_transfer"]:
            raise ValueError(f"Invalid payment method: {payment_method}")
        
        order = cls(
            customer_id=customer_id,
            order_number=order_number,
            shipping_address=shipping_address,
            payment_method=payment_method,
            notes=notes
        )
        
        return order
    
    def add_item(
        self,
        product_id: UUID,
        vendor_id: UUID,
        product_name: str,
        product_sku: str,
        quantity: int,
        unit_price: Money
    ) -> None:
        """Add an item to the order."""
        if not self.status.is_pending():
            raise ValueError("Cannot add items to non-pending order.")
        
        # Check if product already exists
        existing_item = next(
            (item for item in self.items if item.product_id == product_id),
            None
        )
        
        if existing_item:
            # Update quantity
            existing_item.quantity += quantity
            existing_item.total_price = existing_item.calculate_total()
        else:
            # Add new item
            item = OrderItem(
                order_id=self.id,
                product_id=product_id,
                vendor_id=vendor_id,
                product_name=product_name,
                product_sku=product_sku,
                quantity=quantity,
                unit_price=unit_price
            )
            self.items.append(item)
        
        # Recalculate totals
        self._calculate_totals()
        self.updated_at = datetime.utcnow()
    
    def remove_item(self, product_id: UUID) -> None:
        """Remove an item from the order."""
        if not self.status.is_pending():
            raise ValueError("Cannot remove items from non-pending order.")
        
        self.items = [item for item in self.items if item.product_id != product_id]
        self._calculate_totals()
        self.updated_at = datetime.utcnow()
    
    def _calculate_totals(self) -> None:
        """
        Calculate order totals based on business rules.
        
        Rules:
        - Subtotal = Sum of all item totals
        - Tax = Subtotal * 10%
        - Shipping = 30k VND (free if subtotal >= 500k)
        - Total = Subtotal + Tax + Shipping - Discount
        """
        # Calculate subtotal
        subtotal_amount = Decimal("0")
        for item in self.items:
            subtotal_amount += item.total_price.amount
        
        self.subtotal = Money(subtotal_amount)
        
        # Calculate tax (10% VAT)
        self.tax_amount = Money(subtotal_amount * TAX_RATE)
        
        # Calculate shipping (free if >= 500k)
        if subtotal_amount >= FREE_SHIPPING_THRESHOLD:
            self.shipping_amount = Money(Decimal("0"))
        else:
            self.shipping_amount = Money(SHIPPING_FEE)
        
        # Calculate total
        total = subtotal_amount + self.tax_amount.amount + self.shipping_amount.amount - self.discount_amount.amount
        self.total_amount = Money(total)
    
    def confirm(self) -> None:
        """Confirm the order."""
        if not self.status.is_pending():
            raise ValueError("Only pending orders can be confirmed.")
        
        if len(self.items) == 0:
            raise ValueError("Cannot confirm order with no items.")
        
        new_status = OrderStatus(OrderStatusEnum.CONFIRMED)
        if not self.status.can_transition_to(new_status):
            raise ValueError(f"Cannot transition from {self.status} to {new_status}")
        
        self.status = new_status
        self.updated_at = datetime.utcnow()
        
        # Emit event
        from ..events.order_events import OrderConfirmedEvent
        self._add_event(OrderConfirmedEvent(
            order_id=self.id,
            order_number=self.order_number,
            customer_id=self.customer_id
        ))
    
    def update_status(self, new_status: OrderStatusEnum) -> None:
        """Update order status with validation."""
        new_status_vo = OrderStatus(new_status)
        
        if not self.status.can_transition_to(new_status_vo):
            raise ValueError(
                f"Invalid status transition from {self.status.value.value} to {new_status.value}"
            )
        
        self.status = new_status_vo
        self.updated_at = datetime.utcnow()
        
        # Emit corresponding events
        self._emit_status_event(new_status)
    
    def cancel(self, reason: Optional[str] = None) -> None:
        """Cancel the order."""
        if self.status.is_cancelled():
            raise ValueError("Order is already cancelled.")
        
        if self.status.is_delivered():
            raise ValueError("Cannot cancel delivered order.")
        
        new_status = OrderStatus(OrderStatusEnum.CANCELLED)
        if not self.status.can_transition_to(new_status):
            raise ValueError(f"Cannot cancel order in {self.status} status.")
        
        self.status = new_status
        if reason:
            self.notes = f"{self.notes or ''}\nCancelled: {reason}".strip()
        self.updated_at = datetime.utcnow()
        
        # Emit event
        from ..events.order_events import OrderCancelledEvent
        self._add_event(OrderCancelledEvent(
            order_id=self.id,
            order_number=self.order_number,
            customer_id=self.customer_id,
            reason=reason
        ))
    
    def ship(self) -> None:
        """Mark order as shipping."""
        new_status = OrderStatus(OrderStatusEnum.SHIPPING)
        if not self.status.can_transition_to(new_status):
            raise ValueError(f"Cannot ship order in {self.status} status.")
        
        self.status = new_status
        self.updated_at = datetime.utcnow()
    
    def deliver(self) -> None:
        """Mark order as delivered."""
        new_status = OrderStatus(OrderStatusEnum.DELIVERED)
        if not self.status.can_transition_to(new_status):
            raise ValueError(f"Cannot deliver order in {self.status} status.")
        
        self.status = new_status
        self.updated_at = datetime.utcnow()
    
    def _emit_status_event(self, status: OrderStatusEnum) -> None:
        """Emit appropriate event based on status."""
        from ..events.order_events import OrderStatusUpdatedEvent
        self._add_event(OrderStatusUpdatedEvent(
            order_id=self.id,
            order_number=self.order_number,
            old_status=self.status.value.value,
            new_status=status.value
        ))
    
    def get_vendor_ids(self) -> List[UUID]:
        """Get list of unique vendor IDs in this order."""
        return list(set(item.vendor_id for item in self.items))
    
    def get_items_by_vendor(self, vendor_id: UUID) -> List[OrderItem]:
        """Get all items for a specific vendor."""
        return [item for item in self.items if item.vendor_id == vendor_id]
    
    def _add_event(self, event):
        self._events.append(event)
    
    def clear_events(self):
        events = self._events.copy()
        self._events.clear()
        return events
    
    def __repr__(self) -> str:
        return (
            f"Order(id={self.id}, number='{self.order_number}', "
            f"status={self.status}, items={len(self.items)}, total={self.total_amount})"
        )


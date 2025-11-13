"""OrderItem Entity"""
from dataclasses import dataclass, field
from uuid import UUID, uuid4
from decimal import Decimal

from ..value_objects.money import Money


@dataclass
class OrderItem:
    """
    OrderItem entity - part of Order aggregate.
    Represents a line item in an order with product snapshot.
    """
    product_id: UUID
    vendor_id: UUID
    product_name: str          # Snapshot
    product_sku: str           # Snapshot
    quantity: int
    unit_price: Money          # Snapshot
    id: UUID = field(default_factory=uuid4)
    order_id: UUID | None = None
    total_price: Money | None = None
    
    def __post_init__(self):
        if not self.product_name or len(self.product_name.strip()) == 0:
            raise ValueError("Product name cannot be empty.")
        
        if not self.product_sku or len(self.product_sku.strip()) == 0:
            raise ValueError("Product SKU cannot be empty.")
        
        if self.quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")
        
        if self.total_price is None:
            # Auto-calculate total price
            object.__setattr__(
                self,
                'total_price',
                self.unit_price.multiply(Decimal(self.quantity))
            )
    
    def calculate_total(self) -> Money:
        """Calculate total price for this item."""
        return self.unit_price.multiply(Decimal(self.quantity))
    
    def __repr__(self) -> str:
        return f"OrderItem(id={self.id}, product='{self.product_name}', qty={self.quantity}, total={self.total_price})"


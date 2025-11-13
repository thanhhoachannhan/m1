"""
Product Domain Events
Events representing things that happened in the Product domain.
"""
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass(frozen=True)
class ProductCreatedEvent:
    """Event emitted when a new product is created."""
    
    product_id: UUID
    vendor_id: UUID
    name: str
    price: float
    sku: str
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "event_id": str(self.event_id),
            "event_type": "product.created",
            "product_id": str(self.product_id),
            "vendor_id": str(self.vendor_id),
            "name": self.name,
            "price": self.price,
            "sku": self.sku,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass(frozen=True)
class ProductOutOfStockEvent:
    """Event emitted when product runs out of stock."""
    
    product_id: UUID
    product_name: str
    vendor_id: UUID
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "product.stock.out",
            "product_id": str(self.product_id),
            "product_name": self.product_name,
            "vendor_id": str(self.vendor_id),
            "timestamp": self.timestamp.isoformat()
        }


@dataclass(frozen=True)
class ProductLowStockEvent:
    """Event emitted when product stock is low."""
    
    product_id: UUID
    product_name: str
    vendor_id: UUID
    quantity: int
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "product.stock.low",
            "product_id": str(self.product_id),
            "product_name": self.product_name,
            "vendor_id": str(self.vendor_id),
            "quantity": self.quantity,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass(frozen=True)
class ProductUpdatedEvent:
    """Event emitted when product is updated."""
    
    product_id: UUID
    updated_fields: dict
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "product.updated",
            "product_id": str(self.product_id),
            "updated_fields": self.updated_fields,
            "timestamp": self.timestamp.isoformat()
        }


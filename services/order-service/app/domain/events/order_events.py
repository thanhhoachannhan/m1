"""Order Domain Events"""
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Dict, Optional


@dataclass(frozen=True)
class OrderCreatedEvent:
    """Event emitted when an order is created."""
    order_id: UUID
    order_number: str
    customer_id: UUID
    total_amount: str
    items_count: int
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "order.created",
            "timestamp": self.timestamp.isoformat(),
            "data": {
                "order_id": str(self.order_id),
                "order_number": self.order_number,
                "customer_id": str(self.customer_id),
                "total_amount": self.total_amount,
                "items_count": self.items_count
            }
        }


@dataclass(frozen=True)
class OrderConfirmedEvent:
    """Event emitted when an order is confirmed."""
    order_id: UUID
    order_number: str
    customer_id: UUID
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "order.confirmed",
            "timestamp": self.timestamp.isoformat(),
            "data": {
                "order_id": str(self.order_id),
                "order_number": self.order_number,
                "customer_id": str(self.customer_id)
            }
        }


@dataclass(frozen=True)
class OrderCancelledEvent:
    """Event emitted when an order is cancelled."""
    order_id: UUID
    order_number: str
    customer_id: UUID
    reason: Optional[str]
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "order.cancelled",
            "timestamp": self.timestamp.isoformat(),
            "data": {
                "order_id": str(self.order_id),
                "order_number": self.order_number,
                "customer_id": str(self.customer_id),
                "reason": self.reason
            }
        }


@dataclass(frozen=True)
class OrderStatusUpdatedEvent:
    """Event emitted when order status changes."""
    order_id: UUID
    order_number: str
    old_status: str
    new_status: str
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            "event_id": str(self.event_id),
            "event_type": "order.status.updated",
            "timestamp": self.timestamp.isoformat(),
            "data": {
                "order_id": str(self.order_id),
                "order_number": self.order_number,
                "old_status": self.old_status,
                "new_status": self.new_status
            }
        }


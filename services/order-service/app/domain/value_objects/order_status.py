"""Order Status Value Object"""
from enum import Enum
from dataclasses import dataclass


class OrderStatusEnum(str, Enum):
    """Order status enumeration."""
    PENDING = "pending"           # Chờ xác nhận
    CONFIRMED = "confirmed"       # Đã xác nhận
    PROCESSING = "processing"     # Đang xử lý
    SHIPPING = "shipping"         # Đang giao hàng
    DELIVERED = "delivered"       # Đã giao hàng
    CANCELLED = "cancelled"       # Đã hủy
    REFUNDED = "refunded"         # Đã hoàn tiền


@dataclass(frozen=True)
class OrderStatus:
    """
    Value Object for order status with transition rules.
    """
    value: OrderStatusEnum
    
    def __post_init__(self):
        if not isinstance(self.value, OrderStatusEnum):
            raise ValueError(f"Invalid order status: {self.value}")
    
    def can_transition_to(self, new_status: 'OrderStatus') -> bool:
        """
        Check if transition to new status is valid.
        
        Valid transitions:
        - pending → confirmed, cancelled
        - confirmed → processing, cancelled
        - processing → shipping, cancelled
        - shipping → delivered, cancelled
        - delivered → refunded (in some cases)
        - cancelled → (no further transitions)
        - refunded → (no further transitions)
        """
        transitions = {
            OrderStatusEnum.PENDING: [OrderStatusEnum.CONFIRMED, OrderStatusEnum.CANCELLED],
            OrderStatusEnum.CONFIRMED: [OrderStatusEnum.PROCESSING, OrderStatusEnum.CANCELLED],
            OrderStatusEnum.PROCESSING: [OrderStatusEnum.SHIPPING, OrderStatusEnum.CANCELLED],
            OrderStatusEnum.SHIPPING: [OrderStatusEnum.DELIVERED, OrderStatusEnum.CANCELLED],
            OrderStatusEnum.DELIVERED: [OrderStatusEnum.REFUNDED],
            OrderStatusEnum.CANCELLED: [],
            OrderStatusEnum.REFUNDED: []
        }
        
        return new_status.value in transitions.get(self.value, [])
    
    def is_pending(self) -> bool:
        return self.value == OrderStatusEnum.PENDING
    
    def is_confirmed(self) -> bool:
        return self.value == OrderStatusEnum.CONFIRMED
    
    def is_cancelled(self) -> bool:
        return self.value == OrderStatusEnum.CANCELLED
    
    def is_delivered(self) -> bool:
        return self.value == OrderStatusEnum.DELIVERED
    
    def is_final(self) -> bool:
        """Check if status is final (no further transitions)."""
        return self.value in [OrderStatusEnum.CANCELLED, OrderStatusEnum.REFUNDED, OrderStatusEnum.DELIVERED]
    
    def __str__(self) -> str:
        return self.value.value
    
    def __repr__(self) -> str:
        return f"OrderStatus(value={self.value})"


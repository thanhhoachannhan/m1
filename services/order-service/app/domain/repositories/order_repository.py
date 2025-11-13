"""Order Repository Interface"""
from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from ..entities.order import Order


class IOrderRepository(ABC):
    """
    Abstract repository interface for Order entities.
    """
    
    @abstractmethod
    async def save(self, order: Order) -> Order:
        """Save a new order or update existing one."""
        pass
    
    @abstractmethod
    async def find_by_id(self, order_id: UUID) -> Optional[Order]:
        """Find order by ID."""
        pass
    
    @abstractmethod
    async def find_by_order_number(self, order_number: str) -> Optional[Order]:
        """Find order by order number."""
        pass
    
    @abstractmethod
    async def exists_by_order_number(self, order_number: str) -> bool:
        """Check if order number already exists."""
        pass
    
    @abstractmethod
    async def find_by_customer(
        self,
        customer_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """Find orders by customer."""
        pass
    
    @abstractmethod
    async def find_by_vendor(
        self,
        vendor_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """Find orders containing items from specific vendor."""
        pass
    
    @abstractmethod
    async def find_by_status(
        self,
        status: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """Find orders by status."""
        pass
    
    @abstractmethod
    async def count_orders_today(self) -> int:
        """Count orders created today (for order number generation)."""
        pass
    
    @abstractmethod
    async def delete(self, order_id: UUID) -> None:
        """Delete order."""
        pass


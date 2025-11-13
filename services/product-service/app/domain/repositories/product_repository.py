"""
Product Repository Interface
Abstract repository for Product aggregate.
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

from ..entities.product import Product


class IProductRepository(ABC):
    """
    Repository interface for Product aggregate.
    
    Defined in Domain layer, implemented in Infrastructure.
    """
    
    @abstractmethod
    async def save(self, product: Product) -> Product:
        """Save (create or update) a product."""
        pass
    
    @abstractmethod
    async def find_by_id(self, product_id: UUID) -> Optional[Product]:
        """Find product by ID."""
        pass
    
    @abstractmethod
    async def find_by_sku(self, sku: str) -> Optional[Product]:
        """Find product by SKU."""
        pass
    
    @abstractmethod
    async def find_by_slug(self, slug: str) -> Optional[Product]:
        """Find product by slug."""
        pass
    
    @abstractmethod
    async def exists_by_sku(self, sku: str) -> bool:
        """Check if product exists with given SKU."""
        pass
    
    @abstractmethod
    async def find_by_vendor(
        self,
        vendor_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> List[Product]:
        """Find products by vendor with pagination."""
        pass
    
    @abstractmethod
    async def find_by_category(
        self,
        category_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> List[Product]:
        """Find products by category with pagination."""
        pass
    
    @abstractmethod
    async def search(
        self,
        query: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[Product]:
        """Search products by name/description."""
        pass
    
    @abstractmethod
    async def delete(self, product_id: UUID) -> None:
        """Delete product."""
        pass


"""Get Product Use Case"""
from dataclasses import dataclass
from uuid import UUID
from decimal import Decimal
from typing import Optional

from ...domain.repositories.product_repository import IProductRepository
from ...domain.exceptions.product_exceptions import ProductNotFoundException


@dataclass
class GetProductQuery:
    """Query for getting product."""
    product_id: Optional[UUID] = None
    sku: Optional[str] = None
    slug: Optional[str] = None


@dataclass
class GetProductResult:
    """Result of get product query."""
    product_id: UUID
    vendor_id: UUID
    category_id: UUID
    name: str
    slug: str
    description: Optional[str]
    price: Decimal
    compare_price: Optional[Decimal]
    discount_percent: Decimal
    sku: str
    quantity: int
    is_active: bool
    images: list[dict]
    created_at: str


class GetProductUseCase:
    """Use case for retrieving product."""
    
    def __init__(self, product_repository: IProductRepository):
        self.product_repository = product_repository
    
    async def execute(self, query: GetProductQuery) -> GetProductResult:
        """Execute get product use case."""
        # Find product
        product = None
        if query.product_id:
            product = await self.product_repository.find_by_id(query.product_id)
        elif query.sku:
            product = await self.product_repository.find_by_sku(query.sku)
        elif query.slug:
            product = await self.product_repository.find_by_slug(query.slug)
        
        if not product:
            raise ProductNotFoundException(str(query.product_id or query.sku or query.slug))
        
        # Map to result
        return GetProductResult(
            product_id=product.id,
            vendor_id=product.vendor_id,
            category_id=product.category_id,
            name=product.name,
            slug=product.slug,
            description=product.description,
            price=product.price.amount,
            compare_price=product.compare_price.amount if product.compare_price else None,
            discount_percent=product.discount_percent,
            sku=str(product.sku),
            quantity=product.inventory.quantity,
            is_active=product.is_active,
            images=[{"url": img.url, "position": img.position} for img in product.images],
            created_at=product.created_at.isoformat()
        )


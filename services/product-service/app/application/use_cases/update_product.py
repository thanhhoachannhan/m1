"""Update Product Use Case"""
from dataclasses import dataclass
from uuid import UUID
from decimal import Decimal
from typing import Optional

from ...domain.repositories.product_repository import IProductRepository
from ...domain.value_objects.money import Money
from ...domain.value_objects.inventory import Inventory
from ...domain.exceptions.product_exceptions import ProductNotFoundException


@dataclass
class UpdateProductCommand:
    """Command for updating product."""
    product_id: UUID
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    compare_price: Optional[Decimal] = None
    quantity: Optional[int] = None


@dataclass
class UpdateProductResult:
    """Result of product update."""
    product_id: UUID
    name: str
    price: Decimal
    quantity: int
    updated_at: str


class UpdateProductUseCase:
    """Use case for updating product."""
    
    def __init__(self, product_repository: IProductRepository):
        self.product_repository = product_repository
    
    async def execute(self, command: UpdateProductCommand) -> UpdateProductResult:
        """Execute update product use case."""
        # Find product
        product = await self.product_repository.find_by_id(command.product_id)
        if not product:
            raise ProductNotFoundException(str(command.product_id))
        
        # Update fields
        if command.name:
            product.name = command.name
            product.slug = product._generate_slug(command.name)
        
        if command.description is not None:
            product.description = command.description
        
        if command.price is not None:
            price = Money(command.price)
            compare_price = Money(command.compare_price) if command.compare_price else None
            product.update_price(price, compare_price)
        
        if command.quantity is not None:
            product.update_inventory(Inventory(command.quantity))
        
        # Save
        updated_product = await self.product_repository.save(product)
        
        return UpdateProductResult(
            product_id=updated_product.id,
            name=updated_product.name,
            price=updated_product.price.amount,
            quantity=updated_product.inventory.quantity,
            updated_at=updated_product.updated_at.isoformat()
        )


"""
Create Product Use Case
Handles product creation with validation.
"""
from dataclasses import dataclass
from uuid import UUID
from decimal import Decimal
from typing import Optional

from ...domain.entities.product import Product
from ...domain.repositories.product_repository import IProductRepository
from ...domain.repositories.category_repository import ICategoryRepository
from ...domain.value_objects.money import Money
from ...domain.exceptions.product_exceptions import (
    DuplicateSKUException,
    CategoryNotFoundException
)


@dataclass
class CreateProductCommand:
    """Command for creating a new product."""
    vendor_id: UUID
    category_id: UUID
    name: str
    description: str
    price: Decimal
    sku: str
    quantity: int
    compare_price: Optional[Decimal] = None
    weight: Optional[Decimal] = None
    dimensions: Optional[dict] = None  # {length, width, height}
    barcode: Optional[str] = None


@dataclass
class CreateProductResult:
    """Result of product creation."""
    product_id: UUID
    name: str
    slug: str
    price: Decimal
    sku: str
    discount_percent: Decimal


class CreateProductUseCase:
    """
    Use case for creating a new product.
    
    Business Logic:
    1. Check SKU uniqueness
    2. Validate category exists
    3. Create product entity (domain validation)
    4. Save product
    5. Return result
    """
    
    def __init__(
        self,
        product_repository: IProductRepository,
        category_repository: ICategoryRepository
    ):
        self.product_repository = product_repository
        self.category_repository = category_repository
    
    async def execute(self, command: CreateProductCommand) -> CreateProductResult:
        """
        Execute create product use case.
        
        Raises:
            DuplicateSKUException: If SKU already exists
            CategoryNotFoundException: If category doesn't exist
            ValueError: If validation fails
        """
        # Check SKU uniqueness
        if await self.product_repository.exists_by_sku(command.sku):
            raise DuplicateSKUException(command.sku)
        
        # Validate category exists
        category = await self.category_repository.find_by_id(command.category_id)
        if not category:
            raise CategoryNotFoundException(str(command.category_id))
        
        # Create Money value objects
        price = Money(amount=command.price)
        compare_price = Money(amount=command.compare_price) if command.compare_price else None
        
        # Create Dimensions if provided
        dimensions = None
        if command.dimensions:
            from ...domain.value_objects.dimensions import Dimensions
            dimensions = Dimensions(
                length=command.dimensions.get("length"),
                width=command.dimensions.get("width"),
                height=command.dimensions.get("height")
            )
        
        # Create product entity
        product = Product.create(
            vendor_id=command.vendor_id,
            category_id=command.category_id,
            name=command.name,
            price=price,
            sku=command.sku,
            quantity=command.quantity,
            description=command.description,
            compare_price=compare_price,
            weight=command.weight,
            dimensions=dimensions,
            barcode=command.barcode
        )
        
        # Save product
        saved_product = await self.product_repository.save(product)
        
        # Return result
        return CreateProductResult(
            product_id=saved_product.id,
            name=saved_product.name,
            slug=saved_product.slug,
            price=saved_product.price.amount,
            sku=str(saved_product.sku),
            discount_percent=saved_product.discount_percent
        )


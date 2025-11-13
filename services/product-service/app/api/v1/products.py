"""Product API Endpoints"""
from uuid import UUID
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.product_repository_impl import ProductRepositoryImpl
from ...infrastructure.persistence.repositories.category_repository_impl import CategoryRepositoryImpl
from ...application.use_cases.create_product import CreateProductUseCase, CreateProductCommand
from ...application.use_cases.get_product import GetProductUseCase, GetProductQuery
from ...domain.exceptions.product_exceptions import ProductNotFoundException, DuplicateSKUException

router = APIRouter(prefix="/api/v1/products", tags=["products"])


# DTOs
class CreateProductRequest(BaseModel):
    vendor_id: UUID
    category_id: UUID
    name: str
    description: str
    price: Decimal
    sku: str
    quantity: int
    compare_price: Optional[Decimal] = None


class ProductResponse(BaseModel):
    product_id: UUID
    vendor_id: UUID
    category_id: UUID
    name: str
    slug: str
    price: Decimal
    sku: str
    quantity: int
    discount_percent: Decimal
    is_active: bool


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ProductResponse)
async def create_product(
    request: CreateProductRequest,
    db: AsyncSession = Depends(get_db)
):
    """Create a new product."""
    try:
        product_repo = ProductRepositoryImpl(db)
        category_repo = CategoryRepositoryImpl(db)
        use_case = CreateProductUseCase(product_repo, category_repo)
        
        command = CreateProductCommand(
            vendor_id=request.vendor_id,
            category_id=request.category_id,
            name=request.name,
            description=request.description,
            price=request.price,
            sku=request.sku,
            quantity=request.quantity,
            compare_price=request.compare_price
        )
        
        result = await use_case.execute(command)
        
        # Get full product
        get_use_case = GetProductUseCase(product_repo)
        product = await get_use_case.execute(GetProductQuery(product_id=result.product_id))
        
        return ProductResponse(
            product_id=product.product_id,
            vendor_id=product.vendor_id,
            category_id=product.category_id,
            name=product.name,
            slug=product.slug,
            price=product.price,
            sku=product.sku,
            quantity=product.quantity,
            discount_percent=product.discount_percent,
            is_active=product.is_active
        )
    except DuplicateSKUException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get product by ID."""
    try:
        product_repo = ProductRepositoryImpl(db)
        use_case = GetProductUseCase(product_repo)
        product = await use_case.execute(GetProductQuery(product_id=product_id))
        
        return ProductResponse(
            product_id=product.product_id,
            vendor_id=product.vendor_id,
            category_id=product.category_id,
            name=product.name,
            slug=product.slug,
            price=product.price,
            sku=product.sku,
            quantity=product.quantity,
            discount_percent=product.discount_percent,
            is_active=product.is_active
        )
    except ProductNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")


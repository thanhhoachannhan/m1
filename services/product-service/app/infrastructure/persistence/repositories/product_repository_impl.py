"""Product Repository Implementation"""
from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ....domain.entities.product import Product, ProductImage
from ....domain.repositories.product_repository import IProductRepository
from ....domain.value_objects.money import Money
from ....domain.value_objects.sku import SKU
from ....domain.value_objects.inventory import Inventory
from ....domain.value_objects.dimensions import Dimensions
from ..models.product_model import ProductModel, ProductImageModel


class ProductRepositoryImpl(IProductRepository):
    """Implementation of IProductRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, product: Product) -> Product:
        """Save product."""
        existing = await self.session.get(ProductModel, product.id)
        
        if existing:
            self._update_model_from_entity(existing, product)
            model = existing
        else:
            model = self._entity_to_model(product)
            self.session.add(model)
        
        await self.session.flush()
        await self.session.refresh(model, ["images"])
        return self._model_to_entity(model)
    
    async def find_by_id(self, product_id: UUID) -> Optional[Product]:
        """Find product by ID."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(ProductModel.id == product_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def find_by_sku(self, sku: str) -> Optional[Product]:
        """Find product by SKU."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(ProductModel.sku == sku.upper())
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def find_by_slug(self, slug: str) -> Optional[Product]:
        """Find product by slug."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(ProductModel.slug == slug)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def exists_by_sku(self, sku: str) -> bool:
        """Check if SKU exists."""
        stmt = select(ProductModel.id).where(ProductModel.sku == sku.upper())
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    async def find_by_vendor(self, vendor_id: UUID, limit: int = 100, offset: int = 0) -> List[Product]:
        """Find products by vendor."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(
            ProductModel.vendor_id == vendor_id
        ).limit(limit).offset(offset).order_by(ProductModel.created_at.desc())
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def find_by_category(self, category_id: UUID, limit: int = 100, offset: int = 0) -> List[Product]:
        """Find products by category."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(
            ProductModel.category_id == category_id
        ).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def search(self, query: str, limit: int = 100, offset: int = 0) -> List[Product]:
        """Search products."""
        stmt = select(ProductModel).options(selectinload(ProductModel.images)).where(
            ProductModel.name.ilike(f"%{query}%")
        ).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def delete(self, product_id: UUID) -> None:
        """Delete product."""
        model = await self.session.get(ProductModel, product_id)
        if model:
            await self.session.delete(model)
            await self.session.flush()
    
    def _entity_to_model(self, product: Product) -> ProductModel:
        """Convert Entity to Model."""
        model = ProductModel(
            id=product.id,
            vendor_id=product.vendor_id,
            category_id=product.category_id,
            name=product.name,
            slug=product.slug,
            description=product.description,
            price=product.price.amount,
            compare_price=product.compare_price.amount if product.compare_price else None,
            discount_percent=product.discount_percent,
            sku=str(product.sku),
            barcode=product.barcode,
            quantity=product.inventory.quantity,
            track_quantity=product.track_quantity,
            weight=product.weight,
            dimensions=product.dimensions.to_dict() if product.dimensions else None,
            is_active=product.is_active,
            created_at=product.created_at,
            updated_at=product.updated_at
        )
        # Add images
        for img in product.images:
            model.images.append(ProductImageModel(
                id=img.id,
                url=img.url,
                alt_text=img.alt_text,
                position=img.position
            ))
        return model
    
    def _update_model_from_entity(self, model: ProductModel, product: Product) -> None:
        """Update Model from Entity."""
        model.name = product.name
        model.slug = product.slug
        model.description = product.description
        model.price = product.price.amount
        model.compare_price = product.compare_price.amount if product.compare_price else None
        model.discount_percent = product.discount_percent
        model.quantity = product.inventory.quantity
        model.is_active = product.is_active
        model.updated_at = product.updated_at
        
        # Update images
        model.images.clear()
        for img in product.images:
            model.images.append(ProductImageModel(
                id=img.id,
                url=img.url,
                alt_text=img.alt_text,
                position=img.position
            ))
    
    def _model_to_entity(self, model: ProductModel) -> Product:
        """Convert Model to Entity."""
        price = Money(Decimal(str(model.price)))
        compare_price = Money(Decimal(str(model.compare_price))) if model.compare_price else None
        sku = SKU(model.sku)
        inventory = Inventory(model.quantity)
        
        dimensions = None
        if model.dimensions:
            dimensions = Dimensions(
                length=Decimal(str(model.dimensions["length"])),
                width=Decimal(str(model.dimensions["width"])),
                height=Decimal(str(model.dimensions["height"]))
            )
        
        product = Product(
            id=model.id,
            vendor_id=model.vendor_id,
            category_id=model.category_id,
            name=model.name,
            slug=model.slug,
            price=price,
            sku=sku,
            inventory=inventory,
            description=model.description,
            compare_price=compare_price,
            discount_percent=Decimal(str(model.discount_percent)) if model.discount_percent else Decimal("0"),
            barcode=model.barcode,
            weight=Decimal(str(model.weight)) if model.weight else None,
            dimensions=dimensions,
            is_active=model.is_active,
            track_quantity=model.track_quantity,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
        
        # Add images
        for img_model in sorted(model.images, key=lambda x: x.position):
            product.images.append(ProductImage(
                id=img_model.id,
                url=img_model.url,
                alt_text=img_model.alt_text,
                position=img_model.position
            ))
        
        return product


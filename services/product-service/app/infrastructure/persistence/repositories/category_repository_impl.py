"""Category Repository Implementation"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ....domain.entities.category import Category
from ....domain.repositories.category_repository import ICategoryRepository
from ..models.product_model import CategoryModel


class CategoryRepositoryImpl(ICategoryRepository):
    """Implementation of ICategoryRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, category: Category) -> Category:
        """Save category."""
        existing = await self.session.get(CategoryModel, category.id)
        
        if existing:
            existing.name = category.name
            existing.slug = category.slug
            existing.description = category.description
            existing.is_active = category.is_active
            model = existing
        else:
            model = CategoryModel(
                id=category.id,
                name=category.name,
                slug=category.slug,
                description=category.description,
                parent_id=category.parent_id,
                display_order=category.display_order,
                is_active=category.is_active
            )
            self.session.add(model)
        
        await self.session.flush()
        await self.session.refresh(model)
        return self._model_to_entity(model)
    
    async def find_by_id(self, category_id: UUID) -> Optional[Category]:
        """Find category by ID."""
        model = await self.session.get(CategoryModel, category_id)
        return self._model_to_entity(model) if model else None
    
    async def find_by_slug(self, slug: str) -> Optional[Category]:
        """Find category by slug."""
        stmt = select(CategoryModel).where(CategoryModel.slug == slug)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def exists_by_slug(self, slug: str) -> bool:
        """Check if slug exists."""
        stmt = select(CategoryModel.id).where(CategoryModel.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    async def find_root_categories(self) -> List[Category]:
        """Find root categories."""
        stmt = select(CategoryModel).where(CategoryModel.parent_id.is_(None))
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def find_children(self, parent_id: UUID) -> List[Category]:
        """Find child categories."""
        stmt = select(CategoryModel).where(CategoryModel.parent_id == parent_id)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def find_all(self, active_only: bool = True) -> List[Category]:
        """Find all categories."""
        stmt = select(CategoryModel)
        if active_only:
            stmt = stmt.where(CategoryModel.is_active == True)
        result = await self.session.execute(stmt)
        return [self._model_to_entity(m) for m in result.scalars().all()]
    
    async def delete(self, category_id: UUID) -> None:
        """Delete category."""
        model = await self.session.get(CategoryModel, category_id)
        if model:
            await self.session.delete(model)
            await self.session.flush()
    
    def _model_to_entity(self, model: CategoryModel) -> Category:
        """Convert Model to Entity."""
        return Category(
            id=model.id,
            name=model.name,
            slug=model.slug,
            description=model.description,
            parent_id=model.parent_id,
            display_order=model.display_order,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )


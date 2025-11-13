"""Create Category Use Case"""
from dataclasses import dataclass
from uuid import UUID
from typing import Optional

from ...domain.entities.category import Category
from ...domain.repositories.category_repository import ICategoryRepository


@dataclass
class CreateCategoryCommand:
    """Command for creating category."""
    name: str
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    display_order: int = 0


@dataclass
class CreateCategoryResult:
    """Result of category creation."""
    category_id: UUID
    name: str
    slug: str
    parent_id: Optional[UUID]


class CreateCategoryUseCase:
    """Use case for creating category."""
    
    def __init__(self, category_repository: ICategoryRepository):
        self.category_repository = category_repository
    
    async def execute(self, command: CreateCategoryCommand) -> CreateCategoryResult:
        """Execute create category use case."""
        # Create category entity
        category = Category.create(
            name=command.name,
            description=command.description,
            parent_id=command.parent_id,
            display_order=command.display_order
        )
        
        # Save
        saved_category = await self.category_repository.save(category)
        
        return CreateCategoryResult(
            category_id=saved_category.id,
            name=saved_category.name,
            slug=saved_category.slug,
            parent_id=saved_category.parent_id
        )


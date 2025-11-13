"""
Category Repository Interface
Abstract repository for Category entity.
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

from ..entities.category import Category


class ICategoryRepository(ABC):
    """Repository interface for Category entity."""
    
    @abstractmethod
    async def save(self, category: Category) -> Category:
        """Save (create or update) a category."""
        pass
    
    @abstractmethod
    async def find_by_id(self, category_id: UUID) -> Optional[Category]:
        """Find category by ID."""
        pass
    
    @abstractmethod
    async def find_by_slug(self, slug: str) -> Optional[Category]:
        """Find category by slug."""
        pass
    
    @abstractmethod
    async def exists_by_slug(self, slug: str) -> bool:
        """Check if category exists with given slug."""
        pass
    
    @abstractmethod
    async def find_root_categories(self) -> List[Category]:
        """Find all root categories (parent_id = NULL)."""
        pass
    
    @abstractmethod
    async def find_children(self, parent_id: UUID) -> List[Category]:
        """Find child categories of a parent."""
        pass
    
    @abstractmethod
    async def find_all(self, active_only: bool = True) -> List[Category]:
        """Find all categories."""
        pass
    
    @abstractmethod
    async def delete(self, category_id: UUID) -> None:
        """Delete category."""
        pass


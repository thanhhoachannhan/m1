"""
Category Entity
Represents a product category (with nested/hierarchical support).
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Category:
    """
    Category entity for product classification.
    
    Supports hierarchical categories (parent-child relationship).
    
    Business Rules:
    - Slug must be unique (validated at repository level)
    - Parent category can be None (root category)
    - is_active determines visibility
    
    Example:
        # Root category
        electronics = Category.create(
            name="Electronics",
            description="Electronic devices"
        )
        
        # Child category
        phones = Category.create(
            name="Phones",
            parent_id=electronics.id
        )
    """
    
    # Required fields
    name: str
    slug: str
    
    # Identity (with default)
    id: UUID = field(default_factory=uuid4)
    
    # Optional fields
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    
    # Display order
    display_order: int = 0
    
    # Status
    is_active: bool = True
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    @classmethod
    def create(
        cls,
        name: str,
        slug: Optional[str] = None,
        description: Optional[str] = None,
        parent_id: Optional[UUID] = None,
        display_order: int = 0
    ) -> "Category":
        """
        Factory method to create a new category.
        
        Args:
            name: Category name
            slug: URL-friendly slug (auto-generated if None)
            description: Category description
            parent_id: Parent category ID (None for root)
            display_order: Display order
            
        Returns:
            Category: New category entity
        """
        # Auto-generate slug if not provided
        if slug is None:
            slug = cls._generate_slug(name)
        
        return cls(
            name=name,
            slug=slug,
            description=description,
            parent_id=parent_id,
            display_order=display_order,
            is_active=True
        )
    
    def update_info(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        display_order: Optional[int] = None
    ) -> None:
        """Update category information."""
        if name is not None:
            self.name = name
            self.slug = self._generate_slug(name)
        
        if description is not None:
            self.description = description
        
        if display_order is not None:
            self.display_order = display_order
        
        self.updated_at = datetime.utcnow()
    
    def activate(self) -> None:
        """Activate category."""
        self.is_active = True
        self.updated_at = datetime.utcnow()
    
    def deactivate(self) -> None:
        """Deactivate category."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    @staticmethod
    def _generate_slug(name: str) -> str:
        """
        Generate URL-friendly slug from name.
        
        Converts: "Electronics & Gadgets" → "electronics-gadgets"
        Converts: "Áo thun" → "ao-thun" (removes Vietnamese diacritics)
        
        Args:
            name: Category name
            
        Returns:
            str: URL-friendly slug
        """
        import re
        import unicodedata
        
        # Normalize Vietnamese characters (remove diacritics)
        slug = unicodedata.normalize('NFKD', name)
        slug = slug.encode('ascii', 'ignore').decode('ascii')
        
        # Remove special characters, lowercase, replace spaces with hyphens
        slug = slug.lower().strip()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '-', slug)
        slug = re.sub(r'^-+|-+$', '', slug)
        return slug
    
    def __repr__(self) -> str:
        """String representation."""
        return f"Category(id={self.id}, name='{self.name}', slug='{self.slug}')"


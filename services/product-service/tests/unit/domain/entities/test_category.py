"""Unit tests for Category Entity"""
import pytest
from uuid import UUID, uuid4
from app.domain.entities.category import Category


class TestCategoryEntity:
    """Test cases for Category entity."""
    
    def test_create_category(self):
        """Test creating category."""
        category = Category.create(
            name="Electronics",
            description="Electronic devices"
        )
        assert isinstance(category.id, UUID)
        assert category.name == "Electronics"
        assert category.slug == "electronics"
        assert category.is_active is True
    
    def test_create_category_auto_generates_slug(self):
        """Test slug is auto-generated from name."""
        category = Category.create(name="Electronics & Gadgets")
        assert category.slug == "electronics-gadgets"
    
    def test_create_child_category(self):
        """Test creating child category with parent."""
        parent_id = uuid4()
        category = Category.create(
            name="Phones",
            parent_id=parent_id
        )
        assert category.parent_id == parent_id
    
    def test_update_category_info(self):
        """Test updating category information."""
        category = Category.create(name="Electronics")
        category.update_info(
            name="Electronic Devices",
            description="Updated description"
        )
        assert category.name == "Electronic Devices"
        assert category.slug == "electronic-devices"
        assert category.description == "Updated description"
    
    def test_activate_deactivate_category(self):
        """Test activating and deactivating category."""
        category = Category.create(name="Electronics")
        category.deactivate()
        assert category.is_active is False
        
        category.activate()
        assert category.is_active is True
    
    def test_slug_generation_removes_special_chars(self):
        """Test slug generation removes special characters."""
        slug = Category._generate_slug("Áo thun & Quần jean!")
        # Vietnamese characters removed, special chars removed
        assert slug == "ao-thun-quan-jean"


"""Integration tests for CategoryRepository."""
import pytest
from uuid import uuid4

from app.infrastructure.persistence.repositories.category_repository_impl import CategoryRepositoryImpl
from app.domain.entities.category import Category


class TestCategoryRepositoryIntegration:
    """Integration tests for CategoryRepository."""
    
    @pytest.fixture
    def category_repo(self, db_session):
        return CategoryRepositoryImpl(db_session)
    
    @pytest.mark.asyncio
    async def test_save_and_find_by_id(self, category_repo):
        """Test saving and finding category by ID."""
        category = Category.create(
            name="Electronics",
            description="Electronic devices"
        )
        
        # Save
        saved_category = await category_repo.save(category)
        assert saved_category.id == category.id
        
        # Find
        found_category = await category_repo.find_by_id(category.id)
        assert found_category is not None
        assert found_category.id == category.id
        assert found_category.name == "Electronics"
        assert found_category.slug == "electronics"
    
    @pytest.mark.asyncio
    async def test_find_by_slug(self, category_repo):
        """Test finding category by slug."""
        category = Category.create(name="Smartphones")
        await category_repo.save(category)
        
        # Find by slug
        found_category = await category_repo.find_by_slug("smartphones")
        assert found_category is not None
        assert found_category.name == "Smartphones"
        assert found_category.slug == "smartphones"
    
    @pytest.mark.asyncio
    async def test_exists_by_slug(self, category_repo):
        """Test checking slug existence."""
        # Initially should not exist
        exists = await category_repo.exists_by_slug("gaming")
        assert exists is False
        
        # Save category
        category = Category.create(name="Gaming")
        await category_repo.save(category)
        
        # Now should exist
        exists = await category_repo.exists_by_slug("gaming")
        assert exists is True
    
    @pytest.mark.asyncio
    async def test_update_category(self, category_repo):
        """Test updating category."""
        category = Category.create(name="Old Name")
        await category_repo.save(category)
        
        # Update
        category.update_info(name="New Name", description="Updated description")
        updated_category = await category_repo.save(category)
        
        # Verify
        assert updated_category.name == "New Name"
        assert updated_category.slug == "new-name"
        assert updated_category.description == "Updated description"
    
    @pytest.mark.asyncio
    async def test_find_root_categories(self, category_repo):
        """Test finding root categories (no parent)."""
        # Create root categories
        cat1 = Category.create(name="Root 1")
        cat2 = Category.create(name="Root 2")
        
        await category_repo.save(cat1)
        await category_repo.save(cat2)
        
        # Create child category
        child = Category.create(name="Child", parent_id=cat1.id)
        await category_repo.save(child)
        
        # Find root categories
        root_categories = await category_repo.find_root_categories()
        root_names = [c.name for c in root_categories]
        
        assert "Root 1" in root_names
        assert "Root 2" in root_names
        assert "Child" not in root_names
    
    @pytest.mark.asyncio
    async def test_find_children(self, category_repo):
        """Test finding child categories."""
        # Create parent
        parent = Category.create(name="Parent Category")
        await category_repo.save(parent)
        
        # Create children
        child1 = Category.create(name="Child 1", parent_id=parent.id)
        child2 = Category.create(name="Child 2", parent_id=parent.id)
        
        await category_repo.save(child1)
        await category_repo.save(child2)
        
        # Find children
        children = await category_repo.find_children(parent.id)
        child_names = [c.name for c in children]
        
        assert len(children) == 2
        assert "Child 1" in child_names
        assert "Child 2" in child_names
    
    @pytest.mark.asyncio
    async def test_find_all_active_categories(self, category_repo):
        """Test finding all active categories."""
        # Create active category
        active_cat = Category.create(name="Active Category")
        await category_repo.save(active_cat)
        
        # Create and deactivate category
        inactive_cat = Category.create(name="Inactive Category")
        await category_repo.save(inactive_cat)
        inactive_cat.deactivate()
        await category_repo.save(inactive_cat)
        
        # Find all active
        active_categories = await category_repo.find_all(active_only=True)
        active_names = [c.name for c in active_categories]
        
        assert "Active Category" in active_names
        assert "Inactive Category" not in active_names
    
    @pytest.mark.asyncio
    async def test_delete_category(self, category_repo):
        """Test deleting category."""
        category = Category.create(name="To Delete")
        saved_category = await category_repo.save(category)
        
        # Verify exists
        found = await category_repo.find_by_id(saved_category.id)
        assert found is not None
        
        # Delete
        await category_repo.delete(saved_category.id)
        
        # Verify deleted
        found_after_delete = await category_repo.find_by_id(saved_category.id)
        assert found_after_delete is None
    
    @pytest.mark.asyncio
    async def test_category_hierarchy(self, category_repo):
        """Test creating category hierarchy."""
        # Create parent
        parent = Category.create(name="Electronics")
        await category_repo.save(parent)
        
        # Create child
        child = Category.create(name="Smartphones", parent_id=parent.id)
        await category_repo.save(child)
        
        # Create grandchild
        grandchild = Category.create(name="Android", parent_id=child.id)
        await category_repo.save(grandchild)
        
        # Verify hierarchy
        found_child = await category_repo.find_by_id(child.id)
        assert found_child.parent_id == parent.id
        
        found_grandchild = await category_repo.find_by_id(grandchild.id)
        assert found_grandchild.parent_id == child.id
    
    @pytest.mark.asyncio
    async def test_activate_deactivate_category(self, category_repo):
        """Test activating and deactivating category."""
        category = Category.create(name="Toggle Category")
        await category_repo.save(category)
        
        # Initially active
        assert category.is_active is True
        
        # Deactivate
        category.deactivate()
        await category_repo.save(category)
        
        found = await category_repo.find_by_id(category.id)
        assert found.is_active is False
        
        # Activate
        found.activate()
        await category_repo.save(found)
        
        found_again = await category_repo.find_by_id(category.id)
        assert found_again.is_active is True


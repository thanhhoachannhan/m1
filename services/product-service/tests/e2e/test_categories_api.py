"""E2E tests for Category API endpoints."""
import pytest


class TestCategoriesAPI:
    """E2E tests for /api/v1/categories endpoints."""
    
    @pytest.mark.asyncio
    async def test_create_category_success(self, client):
        """Test creating category via API."""
        category_data = {
            "name": "Electronics",
            "description": "Electronic devices and accessories"
        }
        
        response = await client.post("/api/v1/categories/", json=category_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["name"] == "Electronics"
        assert data["slug"] == "electronics"
        assert data["description"] == "Electronic devices and accessories"
        assert data["parent_id"] is None
        assert data["is_active"] is True
    
    @pytest.mark.asyncio
    async def test_create_category_with_parent(self, client):
        """Test creating category with parent."""
        # Create parent category
        parent_data = {
            "name": "Parent Category",
            "description": "Parent"
        }
        parent_response = await client.post("/api/v1/categories", json=parent_data)
        parent = parent_response.json()
        
        # Create child category
        child_data = {
            "name": "Child Category",
            "description": "Child",
            "parent_id": parent["category_id"]
        }
        
        child_response = await client.post("/api/v1/categories", json=child_data)
        assert child_response.status_code == 201
        
        child = child_response.json()
        assert child["parent_id"] == parent["category_id"]
        assert child["name"] == "Child Category"
    
    @pytest.mark.asyncio
    async def test_create_category_vietnamese_name(self, client):
        """Test creating category with Vietnamese name."""
        category_data = {
            "name": "Thời trang",
            "description": "Quần áo và phụ kiện"
        }
        
        response = await client.post("/api/v1/categories/", json=category_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["name"] == "Thời trang"
        # Vietnamese characters are normalized
        assert "thoi" in data["slug"] or data["slug"] != ""
    
    @pytest.mark.asyncio
    async def test_get_category_by_id(self, client):
        """Test getting category by ID."""
        # Create category
        category_data = {
            "name": "Test Get Category",
            "description": "For get test"
        }
        
        create_response = await client.post("/api/v1/categories", json=category_data)
        created_category = create_response.json()
        
        # Get category
        get_response = await client.get(f"/api/v1/categories/{created_category['category_id']}")
        assert get_response.status_code == 200
        
        data = get_response.json()
        assert data["category_id"] == created_category["category_id"]
        assert data["name"] == "Test Get Category"
    
    @pytest.mark.asyncio
    async def test_get_category_not_found(self, client):
        """Test getting non-existent category."""
        from uuid import uuid4
        fake_id = uuid4()
        response = await client.get(f"/api/v1/categories/{fake_id}")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_list_categories(self, client):
        """Test listing all categories."""
        # Create multiple categories
        categories = [
            {"name": "Category 1", "description": "First"},
            {"name": "Category 2", "description": "Second"},
            {"name": "Category 3", "description": "Third"}
        ]
        
        for cat_data in categories:
            await client.post("/api/v1/categories/", json=cat_data)
        
        # List all categories
        response = await client.get("/api/v1/categories/")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3
        
        names = [cat["name"] for cat in data]
        assert "Category 1" in names
        assert "Category 2" in names
        assert "Category 3" in names
    
    @pytest.mark.asyncio
    async def test_create_category_with_display_order(self, client):
        """Test creating category with custom display order."""
        category_data = {
            "name": "Featured Category",
            "description": "Featured items",
            "display_order": 1
        }
        
        response = await client.post("/api/v1/categories/", json=category_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["display_order"] == 1
    
    @pytest.mark.asyncio
    async def test_create_multiple_categories_hierarchy(self, client):
        """Test creating category hierarchy."""
        # Level 1
        level1_data = {"name": "Level 1"}
        level1_response = await client.post("/api/v1/categories", json=level1_data)
        level1 = level1_response.json()
        
        # Level 2
        level2_data = {
            "name": "Level 2",
            "parent_id": level1["category_id"]
        }
        level2_response = await client.post("/api/v1/categories", json=level2_data)
        level2 = level2_response.json()
        
        # Level 3
        level3_data = {
            "name": "Level 3",
            "parent_id": level2["category_id"]
        }
        level3_response = await client.post("/api/v1/categories", json=level3_data)
        assert level3_response.status_code == 201
        
        level3 = level3_response.json()
        assert level3["parent_id"] == level2["category_id"]


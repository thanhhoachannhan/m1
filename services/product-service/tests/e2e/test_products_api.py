"""E2E tests for Product API endpoints."""
import pytest
from uuid import uuid4


class TestProductsAPI:
    """E2E tests for /api/v1/products endpoints."""
    
    @pytest.mark.asyncio
    async def test_create_product_success(self, client):
        """Test creating product via API."""
        # First create a category
        category_data = {
            "name": "Test Category",
            "description": "Test category for products"
        }
        cat_response = await client.post("/api/v1/categories/", json=category_data)
        assert cat_response.status_code == 201
        category = cat_response.json()
        
        # Create product
        product_data = {
            "vendor_id": str(uuid4()),
            "category_id": category["category_id"],
            "name": "Test Product",
            "description": "Test product description",
            "price": "100000",
            "sku": f"TEST-{uuid4().hex[:8].upper()}",
            "quantity": 50
        }
        
        response = await client.post("/api/v1/products/", json=product_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["name"] == "Test Product"
        assert data["sku"] == product_data["sku"]
        assert data["slug"] == "test-product"
        assert data["price"] == "100000" or data["price"] == "100000.00"
        assert data["quantity"] == 50
    
    @pytest.mark.asyncio
    async def test_create_product_with_compare_price(self, client):
        """Test creating product with compare price."""
        # Create category
        category_data = {"name": "Electronics"}
        cat_response = await client.post("/api/v1/categories/", json=category_data)
        category = cat_response.json()
        
        # Create product with discount
        product_data = {
            "vendor_id": str(uuid4()),
            "category_id": category["category_id"],
            "name": "Discounted Product",
            "description": "Product on sale",
            "price": "80000",
            "compare_price": "100000",
            "sku": f"DISC-{uuid4().hex[:8].upper()}",
            "quantity": 30
        }
        
        response = await client.post("/api/v1/products/", json=product_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["price"] == "80000" or data["price"] == "80000.00"
        assert data["discount_percent"] == "20.00"
    
    @pytest.mark.asyncio
    async def test_create_product_duplicate_sku_fails(self, client):
        """Test that duplicate SKU fails."""
        # Create category
        category_data = {"name": "Unique Category"}
        cat_response = await client.post("/api/v1/categories/", json=category_data)
        category = cat_response.json()
        
        sku = f"UNIQUE-{uuid4().hex[:8].upper()}"
        
        # Create first product
        product_data = {
            "vendor_id": str(uuid4()),
            "category_id": category["category_id"],
            "name": "First Product",
            "description": "",
            "price": "100000",
            "sku": sku,
            "quantity": 10
        }
        
        response1 = await client.post("/api/v1/products", json=product_data)
        assert response1.status_code == 201
        
        # Try to create with same SKU
        product_data["name"] = "Second Product"
        response2 = await client.post("/api/v1/products", json=product_data)
        assert response2.status_code == 409  # Conflict
    
    @pytest.mark.asyncio
    async def test_get_product_by_id(self, client):
        """Test getting product by ID."""
        # Create category
        category_data = {"name": "Get Test Category"}
        cat_response = await client.post("/api/v1/categories/", json=category_data)
        category = cat_response.json()
        
        # Create product
        product_data = {
            "vendor_id": str(uuid4()),
            "category_id": category["category_id"],
            "name": "Get Test Product",
            "description": "For get test",
            "price": "50000",
            "sku": f"GET-{uuid4().hex[:8].upper()}",
            "quantity": 25
        }
        
        create_response = await client.post("/api/v1/products", json=product_data)
        created_product = create_response.json()
        
        # Get product
        get_response = await client.get(f"/api/v1/products/{created_product['product_id']}")
        assert get_response.status_code == 200
        
        data = get_response.json()
        assert data["product_id"] == created_product["product_id"]
        assert data["name"] == "Get Test Product"
        assert data["price"] == "50000"
    
    @pytest.mark.asyncio
    async def test_get_product_not_found(self, client):
        """Test getting non-existent product."""
        fake_id = uuid4()
        response = await client.get(f"/api/v1/products/{fake_id}")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_create_product_invalid_category(self, client):
        """Test creating product with invalid category."""
        product_data = {
            "vendor_id": str(uuid4()),
            "category_id": str(uuid4()),  # Non-existent category
            "name": "Invalid Category Product",
            "description": "",
            "price": "100000",
            "sku": f"INVALID-{uuid4().hex[:8].upper()}",
            "quantity": 10
        }
        
        response = await client.post("/api/v1/products/", json=product_data)
        assert response.status_code == 400


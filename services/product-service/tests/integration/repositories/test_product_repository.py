"""Integration tests for ProductRepository."""
import pytest
from uuid import uuid4
from decimal import Decimal

from app.infrastructure.persistence.repositories.product_repository_impl import ProductRepositoryImpl
from app.domain.entities.product import Product
from app.domain.value_objects.money import Money
from app.domain.value_objects.sku import SKU
from app.domain.value_objects.inventory import Inventory
from app.domain.value_objects.dimensions import Dimensions


class TestProductRepositoryIntegration:
    """Integration tests for ProductRepository."""
    
    @pytest.fixture
    def product_repo(self, db_session):
        return ProductRepositoryImpl(db_session)
    
    @pytest.fixture
    def sample_product(self):
        """Create sample product for testing."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        return Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Test Product",
            description="Test description",
            price_amount=Decimal("100000"),
            sku_value="TEST-001",
            quantity=50,
            compare_price_amount=Decimal("120000"),
            weight=Decimal("1.5"),
            dimensions_data={
                "length": Decimal("30"),
                "width": Decimal("20"),
                "height": Decimal("10")
            }
        )
    
    @pytest.mark.asyncio
    async def test_save_and_find_by_id(self, product_repo, sample_product):
        """Test saving and finding product by ID."""
        # Save
        saved_product = await product_repo.save(sample_product)
        assert saved_product.id == sample_product.id
        
        # Find
        found_product = await product_repo.find_by_id(sample_product.id)
        assert found_product is not None
        assert found_product.id == sample_product.id
        assert found_product.name == "Test Product"
        assert found_product.sku.value == "TEST-001"
        assert found_product.price.amount == Decimal("100000")
        assert found_product.inventory.quantity == 50
    
    @pytest.mark.asyncio
    async def test_find_by_sku(self, product_repo, sample_product):
        """Test finding product by SKU."""
        # Save
        await product_repo.save(sample_product)
        
        # Find by SKU
        found_product = await product_repo.find_by_sku("TEST-001")
        assert found_product is not None
        assert found_product.sku.value == "TEST-001"
        assert found_product.name == "Test Product"
    
    @pytest.mark.asyncio
    async def test_find_by_slug(self, product_repo, sample_product):
        """Test finding product by slug."""
        # Save
        await product_repo.save(sample_product)
        
        # Find by slug
        found_product = await product_repo.find_by_slug("test-product")
        assert found_product is not None
        assert found_product.slug == "test-product"
        assert found_product.name == "Test Product"
    
    @pytest.mark.asyncio
    async def test_exists_by_sku(self, product_repo, sample_product):
        """Test checking SKU existence."""
        # Initially should not exist
        exists = await product_repo.exists_by_sku("TEST-001")
        assert exists is False
        
        # Save
        await product_repo.save(sample_product)
        
        # Now should exist
        exists = await product_repo.exists_by_sku("TEST-001")
        assert exists is True
    
    @pytest.mark.asyncio
    async def test_update_product(self, product_repo, sample_product):
        """Test updating product."""
        # Save
        await product_repo.save(sample_product)
        
        # Update
        sample_product.name = "Updated Product"
        sample_product.slug = "updated-product"
        sample_product.update_inventory(quantity_change=100, operation="set")
        
        updated_product = await product_repo.save(sample_product)
        
        # Verify
        assert updated_product.name == "Updated Product"
        assert updated_product.slug == "updated-product"
        assert updated_product.inventory.quantity == 100
    
    @pytest.mark.asyncio
    async def test_save_product_with_images(self, product_repo, sample_product):
        """Test saving product with images."""
        # Add images
        sample_product.add_image("http://minio/image1.jpg", "Image 1", 0)
        sample_product.add_image("http://minio/image2.jpg", "Image 2", 1)
        
        # Save
        saved_product = await product_repo.save(sample_product)
        
        # Find and verify
        found_product = await product_repo.find_by_id(saved_product.id)
        assert found_product is not None
        assert len(found_product.images) == 2
        assert found_product.images[0].url == "http://minio/image1.jpg"
        assert found_product.images[1].url == "http://minio/image2.jpg"
    
    @pytest.mark.asyncio
    async def test_delete_product(self, product_repo, sample_product):
        """Test deleting product."""
        # Save
        saved_product = await product_repo.save(sample_product)
        
        # Verify exists
        found = await product_repo.find_by_id(saved_product.id)
        assert found is not None
        
        # Delete
        await product_repo.delete(saved_product.id)
        
        # Verify deleted
        found_after_delete = await product_repo.find_by_id(saved_product.id)
        assert found_after_delete is None
    
    @pytest.mark.asyncio
    async def test_find_by_vendor(self, product_repo):
        """Test finding products by vendor."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        # Create multiple products for same vendor
        product1 = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Product 1",
            description="",
            price_amount=Decimal("100000"),
            sku_value="VEND-001",
            quantity=10
        )
        
        product2 = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Product 2",
            description="",
            price_amount=Decimal("200000"),
            sku_value="VEND-002",
            quantity=20
        )
        
        await product_repo.save(product1)
        await product_repo.save(product2)
        
        # Find by vendor
        vendor_products = await product_repo.find_by_vendor(vendor_id)
        assert len(vendor_products) >= 2
        assert all(p.vendor_id == vendor_id for p in vendor_products)
    
    @pytest.mark.asyncio
    async def test_find_by_category(self, product_repo):
        """Test finding products by category."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        # Create multiple products in same category
        product1 = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Cat Product 1",
            description="",
            price_amount=Decimal("100000"),
            sku_value="CAT-001",
            quantity=10
        )
        
        product2 = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Cat Product 2",
            description="",
            price_amount=Decimal("200000"),
            sku_value="CAT-002",
            quantity=20
        )
        
        await product_repo.save(product1)
        await product_repo.save(product2)
        
        # Find by category
        category_products = await product_repo.find_by_category(category_id)
        assert len(category_products) >= 2
        assert all(p.category_id == category_id for p in category_products)
    
    @pytest.mark.asyncio
    async def test_search_products(self, product_repo):
        """Test searching products by name."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        product = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Unique Search Term Product",
            description="",
            price_amount=Decimal("100000"),
            sku_value="SEARCH-001",
            quantity=10
        )
        
        await product_repo.save(product)
        
        # Search
        results = await product_repo.search("Unique Search")
        assert len(results) >= 1
        assert any(p.name == "Unique Search Term Product" for p in results)


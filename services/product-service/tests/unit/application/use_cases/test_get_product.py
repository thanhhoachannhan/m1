"""Unit tests for GetProductUseCase"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4
from decimal import Decimal

from app.application.use_cases.get_product import (
    GetProductUseCase,
    GetProductQuery
)
from app.domain.entities.product import Product, ProductImage
from app.domain.value_objects.money import Money
from app.domain.value_objects.sku import SKU
from app.domain.value_objects.inventory import Inventory
from app.domain.exceptions.product_exceptions import ProductNotFoundException


class TestGetProductUseCase:
    """Tests for GetProductUseCase."""
    
    @pytest.fixture
    def mock_product_repo(self):
        return Mock()
    
    @pytest.fixture
    def use_case(self, mock_product_repo):
        return GetProductUseCase(mock_product_repo)
    
    @pytest.fixture
    def sample_product(self):
        """Create a sample product for testing."""
        product = Product(
            id=uuid4(),
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Test Product",
            slug="test-product",
            description="Test description",
            price=Money(Decimal("100000")),
            compare_price=Money(Decimal("120000")),
            cost_per_item=None,
            sku=SKU("TEST-001"),
            inventory=Inventory(50),
            barcode="123456789",
            weight=None,
            dimensions=None,
            is_active=True,
            images=[],
            discount_percent=Decimal("16.67"),
            track_quantity=True
        )
        return product
    
    @pytest.mark.asyncio
    async def test_get_product_by_id_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test getting product by ID successfully."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        
        query = GetProductQuery(product_id=sample_product.id)
        result = await use_case.execute(query)
        
        assert result.product_id == sample_product.id
        assert result.name == "Test Product"
        assert result.slug == "test-product"
        assert result.sku == "TEST-001"
        assert result.price == Decimal("100000")
        assert result.quantity == 50
        mock_product_repo.find_by_id.assert_called_once_with(sample_product.id)
    
    @pytest.mark.asyncio
    async def test_get_product_by_sku_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test getting product by SKU successfully."""
        mock_product_repo.find_by_sku = AsyncMock(return_value=sample_product)
        
        query = GetProductQuery(sku="TEST-001")
        result = await use_case.execute(query)
        
        assert result.product_id == sample_product.id
        assert result.sku == "TEST-001"
        mock_product_repo.find_by_sku.assert_called_once_with("TEST-001")
    
    @pytest.mark.asyncio
    async def test_get_product_by_slug_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test getting product by slug successfully."""
        mock_product_repo.find_by_slug = AsyncMock(return_value=sample_product)
        
        query = GetProductQuery(slug="test-product")
        result = await use_case.execute(query)
        
        assert result.product_id == sample_product.id
        assert result.slug == "test-product"
        mock_product_repo.find_by_slug.assert_called_once_with("test-product")
    
    @pytest.mark.asyncio
    async def test_get_product_not_found_raises_exception(
        self, use_case, mock_product_repo
    ):
        """Test getting non-existent product raises exception."""
        mock_product_repo.find_by_id = AsyncMock(return_value=None)
        
        product_id = uuid4()
        query = GetProductQuery(product_id=product_id)
        
        with pytest.raises(ProductNotFoundException):
            await use_case.execute(query)
    
    @pytest.mark.asyncio
    async def test_get_product_with_images(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test getting product with images."""
        sample_product.images.append(ProductImage(
            url="http://minio/image1.jpg",
            alt_text="Image 1",
            position=0
        ))
        sample_product.images.append(ProductImage(
            url="http://minio/image2.jpg",
            alt_text="Image 2",
            position=1
        ))
        
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        
        query = GetProductQuery(product_id=sample_product.id)
        result = await use_case.execute(query)
        
        assert len(result.images) == 2
        assert result.images[0]["url"] == "http://minio/image1.jpg"
        assert result.images[0]["position"] == 0
    
    @pytest.mark.asyncio
    async def test_get_product_with_discount(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test getting product with discount price."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        
        query = GetProductQuery(product_id=sample_product.id)
        result = await use_case.execute(query)
        
        assert result.price == Decimal("100000")
        assert result.compare_price == Decimal("120000")
        assert result.discount_percent == Decimal("16.67")


"""Unit tests for CreateProductUseCase"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4
from decimal import Decimal

from app.application.use_cases.create_product import (
    CreateProductUseCase,
    CreateProductCommand
)
from app.domain.entities.product import Product
from app.domain.entities.category import Category
from app.domain.value_objects.money import Money
from app.domain.exceptions.product_exceptions import DuplicateSKUException


class TestCreateProductUseCase:
    """Tests for CreateProductUseCase."""
    
    @pytest.fixture
    def mock_product_repo(self):
        return Mock()
    
    @pytest.fixture
    def mock_category_repo(self):
        return Mock()
    
    @pytest.fixture
    def use_case(self, mock_product_repo, mock_category_repo):
        return CreateProductUseCase(mock_product_repo, mock_category_repo)
    
    @pytest.mark.asyncio
    async def test_create_product_success(
        self, use_case, mock_product_repo, mock_category_repo
    ):
        """Test successful product creation."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        # Mock category exists
        category = Category.create(name="Electronics")
        category.id = category_id
        mock_category_repo.find_by_id = AsyncMock(return_value=category)
        
        # Mock SKU doesn't exist
        mock_product_repo.exists_by_sku = AsyncMock(return_value=False)
        
        # Mock save
        product = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Test Product",
            price=Money(Decimal("100000")),
            sku="TEST-001",
            quantity=50
        )
        mock_product_repo.save = AsyncMock(return_value=product)
        
        # Execute
        command = CreateProductCommand(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Test Product",
            description="Test description",
            price=Decimal("100000"),
            sku="TEST-001",
            quantity=50
        )
        result = await use_case.execute(command)
        
        # Assert
        assert result.name == "Test Product"
        assert result.sku == "TEST-001"
        mock_product_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_product_duplicate_sku_raises_exception(
        self, use_case, mock_product_repo
    ):
        """Test creating product with duplicate SKU raises exception."""
        mock_product_repo.exists_by_sku = AsyncMock(return_value=True)
        
        command = CreateProductCommand(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            description="",
            price=Decimal("100000"),
            sku="DUPLICATE-SKU",
            quantity=10
        )
        
        with pytest.raises(DuplicateSKUException):
            await use_case.execute(command)


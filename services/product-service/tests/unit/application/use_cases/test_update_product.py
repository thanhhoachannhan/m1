"""Unit tests for UpdateProductUseCase"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4
from decimal import Decimal

from app.application.use_cases.update_product import (
    UpdateProductUseCase,
    UpdateProductCommand
)
from app.domain.entities.product import Product
from app.domain.value_objects.money import Money
from app.domain.value_objects.sku import SKU
from app.domain.value_objects.inventory import Inventory
from app.domain.exceptions.product_exceptions import ProductNotFoundException


class TestUpdateProductUseCase:
    """Tests for UpdateProductUseCase."""
    
    @pytest.fixture
    def mock_product_repo(self):
        return Mock()
    
    @pytest.fixture
    def use_case(self, mock_product_repo):
        return UpdateProductUseCase(mock_product_repo)
    
    @pytest.fixture
    def sample_product(self):
        """Create a sample product for testing."""
        return Product(
            id=uuid4(),
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Old Name",
            slug="old-name",
            description="Old description",
            price=Money(Decimal("100000")),
            compare_price=None,
            cost_per_item=None,
            sku=SKU("TEST-001"),
            inventory=Inventory(50),
            barcode=None,
            weight=None,
            dimensions=None,
            is_active=True,
            images=[],
            discount_percent=Decimal("0"),
            track_quantity=True
        )
    
    @pytest.mark.asyncio
    async def test_update_product_name_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test updating product name successfully."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        mock_product_repo.save = AsyncMock(return_value=sample_product)
        
        command = UpdateProductCommand(
            product_id=sample_product.id,
            name="New Name"
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "New Name"
        mock_product_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_product_price_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test updating product price successfully."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        mock_product_repo.save = AsyncMock(return_value=sample_product)
        
        command = UpdateProductCommand(
            product_id=sample_product.id,
            price=Decimal("150000"),
            compare_price=Decimal("180000")
        )
        
        result = await use_case.execute(command)
        
        assert result.price == Decimal("150000")
        mock_product_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_product_quantity_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test updating product quantity successfully."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        mock_product_repo.save = AsyncMock(return_value=sample_product)
        
        command = UpdateProductCommand(
            product_id=sample_product.id,
            quantity=100
        )
        
        result = await use_case.execute(command)
        
        assert result.quantity == 100
        mock_product_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_product_not_found_raises_exception(
        self, use_case, mock_product_repo
    ):
        """Test updating non-existent product raises exception."""
        mock_product_repo.find_by_id = AsyncMock(return_value=None)
        
        command = UpdateProductCommand(
            product_id=uuid4(),
            name="New Name"
        )
        
        with pytest.raises(ProductNotFoundException):
            await use_case.execute(command)
    
    @pytest.mark.asyncio
    async def test_update_multiple_fields_success(
        self, use_case, mock_product_repo, sample_product
    ):
        """Test updating multiple fields at once."""
        mock_product_repo.find_by_id = AsyncMock(return_value=sample_product)
        mock_product_repo.save = AsyncMock(return_value=sample_product)
        
        command = UpdateProductCommand(
            product_id=sample_product.id,
            name="New Name",
            description="New description",
            price=Decimal("200000"),
            quantity=75
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "New Name"
        assert result.price == Decimal("200000")
        assert result.quantity == 75
        mock_product_repo.save.assert_called_once()


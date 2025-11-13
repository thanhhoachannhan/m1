"""Unit tests for CreateCategoryUseCase"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.use_cases.create_category import (
    CreateCategoryUseCase,
    CreateCategoryCommand
)
from app.domain.entities.category import Category


class TestCreateCategoryUseCase:
    """Tests for CreateCategoryUseCase."""
    
    @pytest.fixture
    def mock_category_repo(self):
        return Mock()
    
    @pytest.fixture
    def use_case(self, mock_category_repo):
        return CreateCategoryUseCase(mock_category_repo)
    
    @pytest.mark.asyncio
    async def test_create_category_success(
        self, use_case, mock_category_repo
    ):
        """Test successful category creation."""
        category = Category.create(name="Electronics")
        mock_category_repo.save = AsyncMock(return_value=category)
        
        command = CreateCategoryCommand(
            name="Electronics",
            description="Electronic devices"
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "Electronics"
        assert result.slug == "electronics"
        assert result.parent_id is None
        mock_category_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_category_with_parent(
        self, use_case, mock_category_repo
    ):
        """Test creating category with parent."""
        parent_id = uuid4()
        category = Category.create(
            name="Smartphones",
            parent_id=parent_id
        )
        mock_category_repo.save = AsyncMock(return_value=category)
        
        command = CreateCategoryCommand(
            name="Smartphones",
            description="Mobile phones",
            parent_id=parent_id
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "Smartphones"
        assert result.slug == "smartphones"
        assert result.parent_id == parent_id
        mock_category_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_category_with_display_order(
        self, use_case, mock_category_repo
    ):
        """Test creating category with display order."""
        category = Category.create(
            name="Featured",
            display_order=1
        )
        mock_category_repo.save = AsyncMock(return_value=category)
        
        command = CreateCategoryCommand(
            name="Featured",
            description="Featured products",
            display_order=1
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "Featured"
        assert result.slug == "featured"
        mock_category_repo.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_category_vietnamese_name(
        self, use_case, mock_category_repo
    ):
        """Test creating category with Vietnamese name."""
        category = Category.create(name="Điện tử")
        mock_category_repo.save = AsyncMock(return_value=category)
        
        command = CreateCategoryCommand(
            name="Điện tử",
            description="Thiết bị điện tử"
        )
        
        result = await use_case.execute(command)
        
        assert result.name == "Điện tử"
        # NFKD normalization removes 'Đ' diacritic completely
        assert result.slug == "ien-tu"
        mock_category_repo.save.assert_called_once()


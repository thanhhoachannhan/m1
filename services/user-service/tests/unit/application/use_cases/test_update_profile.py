"""
Unit tests for UpdateProfileUseCase
"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.use_cases.update_profile import (
    UpdateProfileUseCase,
    UpdateProfileCommand,
    UpdateProfileResult
)
from app.domain.entities.user import User
from app.domain.repositories.user_repository import IUserRepository
from app.domain.exceptions.user_exceptions import UserNotFoundException


class TestUpdateProfileUseCase:
    """Test cases for UpdateProfileUseCase."""
    
    @pytest.fixture
    def mock_repository(self):
        """Create mock repository."""
        return Mock(spec=IUserRepository)
    
    @pytest.fixture
    def use_case(self, mock_repository):
        """Create use case with mock repository."""
        return UpdateProfileUseCase(mock_repository)
    
    @pytest.fixture
    def test_user(self):
        """Create test user."""
        return User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer"
        )
    
    @pytest.mark.asyncio
    async def test_update_profile_first_name(self, use_case, mock_repository, test_user):
        """Test updating first name."""
        # Arrange
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = UpdateProfileCommand(
            user_id=user_id,
            first_name="Jane"
        )
        
        # Act
        result = await use_case.execute(command)
        
        # Assert
        assert isinstance(result, UpdateProfileResult)
        assert result.first_name == "Jane"
        assert result.user_id == user_id
        
        mock_repository.find_by_id.assert_called_once_with(user_id)
        mock_repository.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_profile_multiple_fields(
        self, use_case, mock_repository, test_user
    ):
        """Test updating multiple profile fields."""
        # Arrange
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = UpdateProfileCommand(
            user_id=user_id,
            first_name="Jane",
            last_name="Smith",
            phone="+84901234567"
        )
        
        # Act
        result = await use_case.execute(command)
        
        # Assert
        assert result.first_name == "Jane"
        assert result.last_name == "Smith"
        assert result.phone == "+84901234567"
        assert result.updated_at is not None
    
    @pytest.mark.asyncio
    async def test_update_profile_user_not_found_raises_exception(
        self, use_case, mock_repository
    ):
        """Test updating profile of non-existent user raises exception."""
        # Arrange
        user_id = uuid4()
        mock_repository.find_by_id = AsyncMock(return_value=None)
        
        command = UpdateProfileCommand(
            user_id=user_id,
            first_name="Jane"
        )
        
        # Act & Assert
        with pytest.raises(UserNotFoundException, match="User .* không tồn tại"):
            await use_case.execute(command)
        
        mock_repository.save.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_profile_no_changes(self, use_case, mock_repository, test_user):
        """Test updating profile with no changes still works."""
        # Arrange
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = UpdateProfileCommand(
            user_id=user_id,
            first_name=None,
            last_name=None,
            phone=None
        )
        
        # Act
        result = await use_case.execute(command)
        
        # Assert
        assert result.first_name == "John"  # Unchanged
        assert result.last_name == "Doe"  # Unchanged


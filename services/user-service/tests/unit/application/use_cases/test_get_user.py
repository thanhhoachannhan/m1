"""
Unit tests for GetUserByIdUseCase
"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.use_cases.get_user import (
    GetUserByIdUseCase,
    GetUserQuery,
    GetUserResult
)
from app.domain.entities.user import User
from app.domain.repositories.user_repository import IUserRepository
from app.domain.exceptions.user_exceptions import UserNotFoundException


class TestGetUserByIdUseCase:
    """Test cases for GetUserByIdUseCase."""
    
    @pytest.fixture
    def mock_repository(self):
        """Create mock repository."""
        return Mock(spec=IUserRepository)
    
    @pytest.fixture
    def use_case(self, mock_repository):
        """Create use case with mock repository."""
        return GetUserByIdUseCase(mock_repository)
    
    @pytest.fixture
    def test_user(self):
        """Create test user."""
        return User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer",
            phone="+84901234567"
        )
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_success(self, use_case, mock_repository, test_user):
        """Test successfully retrieving user by ID."""
        # Arrange
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        
        query = GetUserQuery(user_id=user_id)
        
        # Act
        result = await use_case.execute(query)
        
        # Assert
        assert isinstance(result, GetUserResult)
        assert result.user_id == user_id
        assert result.email == "test@example.com"
        assert result.username == "testuser"
        assert result.first_name == "John"
        assert result.last_name == "Doe"
        assert result.full_name == "John Doe"
        assert result.phone == "+84901234567"
        assert result.role == "customer"
        assert result.is_active is True
        assert result.is_verified is False
        assert result.created_at is not None
        assert result.last_login is None
        
        mock_repository.find_by_id.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found_raises_exception(
        self, use_case, mock_repository
    ):
        """Test retrieving non-existent user raises exception."""
        # Arrange
        user_id = uuid4()
        mock_repository.find_by_id = AsyncMock(return_value=None)
        
        query = GetUserQuery(user_id=user_id)
        
        # Act & Assert
        with pytest.raises(UserNotFoundException, match="User .* không tồn tại"):
            await use_case.execute(query)
        
        mock_repository.find_by_id.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_get_user_with_last_login(self, use_case, mock_repository, test_user):
        """Test retrieving user with last_login timestamp."""
        # Arrange
        test_user.record_login()  # Set last_login
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        
        query = GetUserQuery(user_id=user_id)
        
        # Act
        result = await use_case.execute(query)
        
        # Assert
        assert result.last_login is not None
        assert isinstance(result.last_login, str)  # ISO format
    
    @pytest.mark.asyncio
    async def test_get_user_verified(self, use_case, mock_repository, test_user):
        """Test retrieving verified user."""
        # Arrange
        test_user.verify_email()
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        
        query = GetUserQuery(user_id=user_id)
        
        # Act
        result = await use_case.execute(query)
        
        # Assert
        assert result.is_verified is True
    
    @pytest.mark.asyncio
    async def test_get_user_deactivated(self, use_case, mock_repository, test_user):
        """Test retrieving deactivated user."""
        # Arrange
        test_user.deactivate()
        user_id = test_user.id
        mock_repository.find_by_id = AsyncMock(return_value=test_user)
        
        query = GetUserQuery(user_id=user_id)
        
        # Act
        result = await use_case.execute(query)
        
        # Assert
        assert result.is_active is False


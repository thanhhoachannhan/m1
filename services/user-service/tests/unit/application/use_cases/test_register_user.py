"""
Unit tests for RegisterUserUseCase
"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.use_cases.register_user import (
    RegisterUserUseCase,
    RegisterUserCommand,
    RegisterUserResult
)
from app.domain.entities.user import User
from app.domain.repositories.user_repository import IUserRepository
from app.domain.exceptions.user_exceptions import UserAlreadyExistsException


class TestRegisterUserUseCase:
    """Test cases for RegisterUserUseCase."""
    
    @pytest.fixture
    def mock_repository(self):
        """Create mock repository."""
        return Mock(spec=IUserRepository)
    
    @pytest.fixture
    def use_case(self, mock_repository):
        """Create use case with mock repository."""
        return RegisterUserUseCase(mock_repository)
    
    @pytest.fixture
    def valid_command(self):
        """Create valid registration command."""
        return RegisterUserCommand(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer"
        )
    
    @pytest.mark.asyncio
    async def test_register_user_success(self, use_case, mock_repository, valid_command):
        """Test successful user registration."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=False)
        mock_repository.exists_by_username = AsyncMock(return_value=False)
        
        # Mock saved user
        saved_user = User.create(
            email=valid_command.email,
            username=valid_command.username,
            password=valid_command.password,
            first_name=valid_command.first_name,
            last_name=valid_command.last_name,
            role=valid_command.role
        )
        mock_repository.save = AsyncMock(return_value=saved_user)
        
        # Act
        result = await use_case.execute(valid_command)
        
        # Assert
        assert isinstance(result, RegisterUserResult)
        assert result.email == valid_command.email
        assert result.username == valid_command.username
        assert result.first_name == valid_command.first_name
        assert result.last_name == valid_command.last_name
        assert result.role == valid_command.role
        assert result.is_active is True
        assert result.is_verified is False
        
        # Verify repository calls
        mock_repository.exists_by_email.assert_called_once_with(valid_command.email)
        mock_repository.exists_by_username.assert_called_once_with(valid_command.username)
        mock_repository.save.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_register_user_duplicate_email_raises_exception(
        self, use_case, mock_repository, valid_command
    ):
        """Test registration with duplicate email raises exception."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=True)
        
        # Act & Assert
        with pytest.raises(UserAlreadyExistsException, match="Email .* đã được sử dụng"):
            await use_case.execute(valid_command)
        
        # Verify repository calls
        mock_repository.exists_by_email.assert_called_once_with(valid_command.email)
        mock_repository.save.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_register_user_duplicate_username_raises_exception(
        self, use_case, mock_repository, valid_command
    ):
        """Test registration with duplicate username raises exception."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=False)
        mock_repository.exists_by_username = AsyncMock(return_value=True)
        
        # Act & Assert
        with pytest.raises(UserAlreadyExistsException, match="Username .* đã tồn tại"):
            await use_case.execute(valid_command)
        
        # Verify repository calls
        mock_repository.exists_by_email.assert_called_once()
        mock_repository.exists_by_username.assert_called_once_with(valid_command.username)
        mock_repository.save.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_register_user_invalid_email_raises_exception(
        self, use_case, mock_repository
    ):
        """Test registration with invalid email raises ValueError."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=False)
        mock_repository.exists_by_username = AsyncMock(return_value=False)
        
        invalid_command = RegisterUserCommand(
            email="invalid-email",  # Invalid format
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Email không hợp lệ"):
            await use_case.execute(invalid_command)
    
    @pytest.mark.asyncio
    async def test_register_user_weak_password_raises_exception(
        self, use_case, mock_repository
    ):
        """Test registration with weak password raises ValueError."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=False)
        mock_repository.exists_by_username = AsyncMock(return_value=False)
        
        weak_password_command = RegisterUserCommand(
            email="test@example.com",
            username="testuser",
            password="weak",  # Too weak
            first_name="John",
            last_name="Doe"
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Mật khẩu"):
            await use_case.execute(weak_password_command)
    
    @pytest.mark.asyncio
    async def test_register_vendor_user(self, use_case, mock_repository):
        """Test registering a vendor user."""
        # Arrange
        mock_repository.exists_by_email = AsyncMock(return_value=False)
        mock_repository.exists_by_username = AsyncMock(return_value=False)
        
        vendor_command = RegisterUserCommand(
            email="vendor@example.com",
            username="vendoruser",
            password="SecurePass123",
            first_name="Jane",
            last_name="Smith",
            role="vendor",
            phone="+84901234567"
        )
        
        saved_user = User.create(
            email=vendor_command.email,
            username=vendor_command.username,
            password=vendor_command.password,
            first_name=vendor_command.first_name,
            last_name=vendor_command.last_name,
            role=vendor_command.role,
            phone=vendor_command.phone
        )
        mock_repository.save = AsyncMock(return_value=saved_user)
        
        # Act
        result = await use_case.execute(vendor_command)
        
        # Assert
        assert result.role == "vendor"
        assert result.username == "vendoruser"


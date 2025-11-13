"""
Unit tests for AuthenticateUserUseCase
"""
import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.use_cases.authenticate_user import (
    AuthenticateUserUseCase,
    AuthenticateUserCommand,
    AuthenticateUserResult
)
from app.application.services.jwt_service import JWTService
from app.domain.entities.user import User
from app.domain.repositories.user_repository import IUserRepository
from app.domain.exceptions.user_exceptions import (
    InvalidCredentialsException,
    AccountDisabledException
)


class TestAuthenticateUserUseCase:
    """Test cases for AuthenticateUserUseCase."""
    
    @pytest.fixture
    def mock_repository(self):
        """Create mock repository."""
        return Mock(spec=IUserRepository)
    
    @pytest.fixture
    def jwt_service(self):
        """Create JWT service."""
        return JWTService(
            secret_key="test-secret-key",
            algorithm="HS256",
            access_token_expire_minutes=30,
            refresh_token_expire_days=7
        )
    
    @pytest.fixture
    def use_case(self, mock_repository, jwt_service):
        """Create use case with dependencies."""
        return AuthenticateUserUseCase(mock_repository, jwt_service)
    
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
    async def test_authenticate_user_success_with_username(
        self, use_case, mock_repository, test_user
    ):
        """Test successful authentication with username."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="testuser",
            password="SecurePass123"
        )
        
        # Act
        result = await use_case.execute(command)
        
        # Assert
        assert isinstance(result, AuthenticateUserResult)
        assert result.access_token is not None
        assert result.refresh_token is not None
        assert result.token_type == "bearer"
        assert result.expires_in == 1800
        
        # Verify repository calls
        mock_repository.find_by_username.assert_called_once_with("testuser")
        mock_repository.save.assert_called_once()  # Updated last_login
    
    @pytest.mark.asyncio
    async def test_authenticate_user_success_with_email(
        self, use_case, mock_repository, test_user
    ):
        """Test successful authentication with email."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=None)
        mock_repository.find_by_email = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="test@example.com",
            password="SecurePass123"
        )
        
        # Act
        result = await use_case.execute(command)
        
        # Assert
        assert isinstance(result, AuthenticateUserResult)
        assert result.access_token is not None
        mock_repository.find_by_username.assert_called_once()
        mock_repository.find_by_email.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_authenticate_user_not_found_raises_exception(
        self, use_case, mock_repository
    ):
        """Test authentication with non-existent user raises exception."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=None)
        mock_repository.find_by_email = AsyncMock(return_value=None)
        
        command = AuthenticateUserCommand(
            username="nonexistent",
            password="SecurePass123"
        )
        
        # Act & Assert
        with pytest.raises(InvalidCredentialsException, match="Sai username hoặc mật khẩu"):
            await use_case.execute(command)
    
    @pytest.mark.asyncio
    async def test_authenticate_user_wrong_password_raises_exception(
        self, use_case, mock_repository, test_user
    ):
        """Test authentication with wrong password raises exception."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="testuser",
            password="WrongPassword123"
        )
        
        # Act & Assert
        with pytest.raises(InvalidCredentialsException, match="Sai username hoặc mật khẩu"):
            await use_case.execute(command)
    
    @pytest.mark.asyncio
    async def test_authenticate_user_inactive_account_raises_exception(
        self, use_case, mock_repository, test_user
    ):
        """Test authentication with disabled account raises exception."""
        # Arrange
        test_user.deactivate()
        mock_repository.find_by_username = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="testuser",
            password="SecurePass123"
        )
        
        # Act & Assert
        with pytest.raises(AccountDisabledException, match="Tài khoản đã bị vô hiệu hóa"):
            await use_case.execute(command)
    
    @pytest.mark.asyncio
    async def test_authenticate_normalizes_username(
        self, use_case, mock_repository, test_user
    ):
        """Test username is normalized to lowercase."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="  TestUser  ",  # Mixed case with spaces
            password="SecurePass123"
        )
        
        # Act
        await use_case.execute(command)
        
        # Assert
        mock_repository.find_by_username.assert_called_once_with("testuser")
    
    @pytest.mark.asyncio
    async def test_authenticate_updates_last_login(
        self, use_case, mock_repository, test_user
    ):
        """Test authentication updates last_login timestamp."""
        # Arrange
        mock_repository.find_by_username = AsyncMock(return_value=test_user)
        mock_repository.save = AsyncMock(return_value=test_user)
        
        command = AuthenticateUserCommand(
            username="testuser",
            password="SecurePass123"
        )
        
        # Act
        await use_case.execute(command)
        
        # Assert
        assert test_user.last_login is not None
        mock_repository.save.assert_called_once()


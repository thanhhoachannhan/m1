"""
Unit tests for User Entity
"""
import pytest
from uuid import UUID
from datetime import datetime
from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.role import UserRole
from app.domain.events.user_events import UserRegisteredEvent, UserVerifiedEvent, UserProfileUpdatedEvent
from app.domain.exceptions.user_exceptions import InvalidUserStateException


class TestUserEntity:
    """Test cases for User entity."""
    
    def test_create_user_with_valid_data(self):
        """Test creating user with valid data."""
        # Arrange & Act
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer"
        )
        
        # Assert
        assert isinstance(user.id, UUID)
        assert str(user.email) == "test@example.com"
        assert user.username == "testuser"
        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.role == UserRole.CUSTOMER
        assert user.is_active is True
        assert user.is_verified is False
        assert isinstance(user.created_at, datetime)
    
    def test_create_user_normalizes_username(self):
        """Test username is normalized to lowercase."""
        # Arrange & Act
        user = User.create(
            email="test@example.com",
            username="TestUser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Assert
        assert user.username == "testuser"
    
    def test_create_user_emits_registered_event(self):
        """Test UserRegisteredEvent is emitted on creation."""
        # Arrange & Act
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer"
        )
        
        # Assert
        events = user.clear_events()
        assert len(events) == 1
        assert isinstance(events[0], UserRegisteredEvent)
        assert events[0].user_id == user.id
        assert events[0].email == "test@example.com"
        assert events[0].username == "testuser"
        assert events[0].role == "customer"
    
    def test_create_user_with_vendor_role(self):
        """Test creating user with vendor role."""
        # Arrange & Act
        user = User.create(
            email="vendor@example.com",
            username="vendoruser",
            password="SecurePass123",
            first_name="Jane",
            last_name="Smith",
            role="vendor"
        )
        
        # Assert
        assert user.role == UserRole.VENDOR
    
    def test_create_user_with_phone(self):
        """Test creating user with optional phone number."""
        # Arrange & Act
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            phone="+84901234567"
        )
        
        # Assert
        assert user.phone == "+84901234567"
    
    def test_create_user_username_too_short_raises_error(self):
        """Test username shorter than 3 chars raises ValueError."""
        # Act & Assert
        with pytest.raises(ValueError, match="3-100 ký tự"):
            User.create(
                email="test@example.com",
                username="ab",
                password="SecurePass123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_create_user_username_too_long_raises_error(self):
        """Test username longer than 100 chars raises ValueError."""
        # Arrange
        long_username = "a" * 101
        
        # Act & Assert
        with pytest.raises(ValueError, match="3-100 ký tự"):
            User.create(
                email="test@example.com",
                username=long_username,
                password="SecurePass123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_create_user_invalid_email_raises_error(self):
        """Test invalid email raises ValueError."""
        # Act & Assert
        with pytest.raises(ValueError, match="Email không hợp lệ"):
            User.create(
                email="invalid-email",
                username="testuser",
                password="SecurePass123",
                first_name="John",
                last_name="Doe"
            )
    
    def test_create_user_weak_password_raises_error(self):
        """Test weak password raises ValueError."""
        # Act & Assert
        with pytest.raises(ValueError, match="Mật khẩu"):
            User.create(
                email="test@example.com",
                username="testuser",
                password="weak",
                first_name="John",
                last_name="Doe"
            )
    
    def test_verify_email_success(self):
        """Test verifying email successfully."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        user.clear_events()  # Clear registration event
        
        # Act
        user.verify_email()
        
        # Assert
        assert user.is_verified is True
        events = user.clear_events()
        assert len(events) == 1
        assert isinstance(events[0], UserVerifiedEvent)
        assert events[0].user_id == user.id
    
    def test_verify_email_already_verified_raises_error(self):
        """Test verifying already verified email raises exception."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        user.verify_email()
        
        # Act & Assert
        with pytest.raises(InvalidUserStateException, match="đã được xác thực"):
            user.verify_email()
    
    def test_update_profile_first_name(self):
        """Test updating first name."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        user.clear_events()
        
        # Act
        user.update_profile(first_name="Jane")
        
        # Assert
        assert user.first_name == "Jane"
        events = user.clear_events()
        assert len(events) == 1
        assert isinstance(events[0], UserProfileUpdatedEvent)
        assert events[0].updated_fields == {"first_name": "Jane"}
    
    def test_update_profile_multiple_fields(self):
        """Test updating multiple profile fields."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        user.clear_events()
        
        # Act
        user.update_profile(
            first_name="Jane",
            last_name="Smith",
            phone="+84901234567"
        )
        
        # Assert
        assert user.first_name == "Jane"
        assert user.last_name == "Smith"
        assert user.phone == "+84901234567"
        events = user.clear_events()
        assert len(events) == 1
        assert "first_name" in events[0].updated_fields
        assert "last_name" in events[0].updated_fields
        assert "phone" in events[0].updated_fields
    
    def test_change_password(self):
        """Test changing password."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="OldPass123",
            first_name="John",
            last_name="Doe"
        )
        old_password_hash = user.password.hashed_value
        
        # Act
        user.change_password("NewPass456")
        
        # Assert
        assert user.password.hashed_value != old_password_hash
        assert user.password.verify("NewPass456")
        assert not user.password.verify("OldPass123")
    
    def test_deactivate_user(self):
        """Test deactivating user."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act
        user.deactivate()
        
        # Assert
        assert user.is_active is False
    
    def test_activate_user(self):
        """Test activating user."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        user.deactivate()
        
        # Act
        user.activate()
        
        # Assert
        assert user.is_active is True
    
    def test_record_login(self):
        """Test recording login timestamp."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act
        user.record_login()
        
        # Assert
        assert user.last_login is not None
        assert isinstance(user.last_login, datetime)
    
    def test_full_name_property(self):
        """Test full_name property returns correct value."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act
        full_name = user.full_name
        
        # Assert
        assert full_name == "John Doe"
    
    def test_clear_events_removes_events(self):
        """Test clearing events returns and removes all events."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act
        events = user.clear_events()
        remaining_events = user.clear_events()
        
        # Assert
        assert len(events) == 1  # UserRegisteredEvent
        assert len(remaining_events) == 0
    
    def test_user_repr(self):
        """Test user string representation."""
        # Arrange
        user = User.create(
            email="test@example.com",
            username="testuser",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        
        # Act
        repr_str = repr(user)
        
        # Assert
        assert "User" in repr_str
        assert "testuser" in repr_str
        assert str(user.id) in repr_str


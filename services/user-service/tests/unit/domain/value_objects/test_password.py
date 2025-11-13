"""
Unit tests for Password Value Object
"""
import pytest
from app.domain.value_objects.password import Password


class TestPasswordValueObject:
    """Test cases for Password value object."""
    
    def test_create_password_with_valid_strength(self):
        """Test creating password with valid strength."""
        # Arrange & Act
        password = Password.create("SecurePass123")
        
        # Assert
        assert password.hashed_value is not None
        assert password.hashed_value != "SecurePass123"  # Should be hashed
        assert password.hashed_value.startswith("$2b$")  # bcrypt format
    
    def test_verify_correct_password(self):
        """Test verifying correct password returns True."""
        # Arrange
        plain_password = "SecurePass123"
        password = Password.create(plain_password)
        
        # Act
        result = password.verify(plain_password)
        
        # Assert
        assert result is True
    
    def test_verify_incorrect_password(self):
        """Test verifying incorrect password returns False."""
        # Arrange
        password = Password.create("SecurePass123")
        
        # Act
        result = password.verify("WrongPassword")
        
        # Assert
        assert result is False
    
    def test_password_too_short_raises_error(self):
        """Test password shorter than 8 characters raises ValueError."""
        # Arrange
        short_password = "Pass1"
        
        # Act & Assert
        with pytest.raises(ValueError, match="ít nhất 8 ký tự"):
            Password.create(short_password)
    
    def test_password_without_uppercase_raises_error(self):
        """Test password without uppercase letter raises ValueError."""
        # Arrange
        no_upper = "password123"
        
        # Act & Assert
        with pytest.raises(ValueError, match="ít nhất 1 chữ hoa"):
            Password.create(no_upper)
    
    def test_password_without_lowercase_raises_error(self):
        """Test password without lowercase letter raises ValueError."""
        # Arrange
        no_lower = "PASSWORD123"
        
        # Act & Assert
        with pytest.raises(ValueError, match="ít nhất 1 chữ thường"):
            Password.create(no_lower)
    
    def test_password_without_digit_raises_error(self):
        """Test password without digit raises ValueError."""
        # Arrange
        no_digit = "PasswordOnly"
        
        # Act & Assert
        with pytest.raises(ValueError, match="ít nhất 1 số"):
            Password.create(no_digit)
    
    def test_from_hash_creates_password(self):
        """Test creating password from existing hash."""
        # Arrange
        existing_hash = "$2b$12$abcdefghijklmnopqrstuvwxyz1234567890"
        
        # Act
        password = Password.from_hash(existing_hash)
        
        # Assert
        assert password.hashed_value == existing_hash
    
    def test_password_hashing_is_different_each_time(self):
        """Test same password produces different hashes (due to salt)."""
        # Arrange
        plain_password = "SecurePass123"
        
        # Act
        password1 = Password.create(plain_password)
        password2 = Password.create(plain_password)
        
        # Assert
        assert password1.hashed_value != password2.hashed_value
        assert password1.verify(plain_password)
        assert password2.verify(plain_password)
    
    def test_password_is_immutable(self):
        """Test password value cannot be changed after creation."""
        # Arrange
        password = Password.create("SecurePass123")
        
        # Act & Assert
        with pytest.raises(Exception):  # frozen dataclass
            password.hashed_value = "new_hash"
    
    def test_password_repr_doesnt_expose_hash(self):
        """Test password repr doesn't expose the hash value."""
        # Arrange
        password = Password.create("SecurePass123")
        
        # Act
        repr_str = repr(password)
        
        # Assert
        assert "***" in repr_str
        assert password.hashed_value not in repr_str
    
    def test_verify_with_invalid_hash_returns_false(self):
        """Test verify returns False for invalid hash."""
        # Arrange
        password = Password.from_hash("invalid_hash")
        
        # Act
        result = password.verify("anypassword")
        
        # Assert
        assert result is False
    
    def test_password_with_special_characters(self):
        """Test password with special characters is valid."""
        # Arrange & Act
        password = Password.create("Secure@Pass123!")
        
        # Assert
        assert password.verify("Secure@Pass123!")


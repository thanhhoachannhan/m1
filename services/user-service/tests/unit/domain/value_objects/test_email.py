"""
Unit tests for Email Value Object
"""
import pytest
from app.domain.value_objects.email import Email


class TestEmailValueObject:
    """Test cases for Email value object."""
    
    def test_valid_email_creation(self):
        """Test creating email with valid format."""
        # Arrange & Act
        email = Email("user@example.com")
        
        # Assert
        assert str(email) == "user@example.com"
        assert email.value == "user@example.com"
    
    def test_email_normalized_to_lowercase(self):
        """Test email is converted to lowercase."""
        # Arrange & Act
        email = Email("User@Example.COM")
        
        # Assert
        assert str(email) == "user@example.com"
    
    def test_email_whitespace_trimmed(self):
        """Test whitespace is trimmed from email."""
        # Arrange & Act
        email = Email("  user@example.com  ")
        
        # Assert
        assert str(email) == "user@example.com"
    
    def test_invalid_email_format_raises_error(self):
        """Test invalid email format raises ValueError."""
        # Arrange
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "user@",
            "user@.com",
            "user@domain",
            "user domain@example.com",
            ""
        ]
        
        # Act & Assert
        for invalid in invalid_emails:
            with pytest.raises(ValueError, match="Email không hợp lệ"):
                Email(invalid)
    
    def test_email_with_plus_sign(self):
        """Test email with + sign is valid."""
        # Arrange & Act
        email = Email("user+tag@example.com")
        
        # Assert
        assert str(email) == "user+tag@example.com"
    
    def test_email_with_subdomain(self):
        """Test email with subdomain is valid."""
        # Arrange & Act
        email = Email("user@mail.example.com")
        
        # Assert
        assert str(email) == "user@mail.example.com"
    
    def test_email_with_numbers(self):
        """Test email with numbers is valid."""
        # Arrange & Act
        email = Email("user123@example123.com")
        
        # Assert
        assert str(email) == "user123@example123.com"
    
    def test_email_is_immutable(self):
        """Test email value cannot be changed after creation."""
        # Arrange
        email = Email("user@example.com")
        
        # Act & Assert
        with pytest.raises(Exception):  # dataclass frozen raises AttributeError or FrozenInstanceError
            email.value = "newuser@example.com"
    
    def test_email_equality(self):
        """Test two emails with same value are equal."""
        # Arrange
        email1 = Email("user@example.com")
        email2 = Email("USER@example.com")  # Different case
        
        # Act & Assert
        assert email1 == email2  # Should be equal (both lowercase)
    
    def test_email_repr(self):
        """Test email string representation."""
        # Arrange
        email = Email("user@example.com")
        
        # Act
        repr_str = repr(email)
        
        # Assert
        assert "Email" in repr_str
        assert "user@example.com" in repr_str


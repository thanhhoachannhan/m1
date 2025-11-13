"""
Unit tests for Role Value Object
"""
import pytest
from app.domain.value_objects.role import UserRole


class TestUserRoleValueObject:
    """Test cases for UserRole value object."""
    
    def test_customer_role(self):
        """Test customer role creation."""
        # Arrange & Act
        role = UserRole.CUSTOMER
        
        # Assert
        assert str(role) == "customer"
        assert role.value == "customer"
    
    def test_vendor_role(self):
        """Test vendor role creation."""
        # Arrange & Act
        role = UserRole.VENDOR
        
        # Assert
        assert str(role) == "vendor"
        assert role.value == "vendor"
    
    def test_admin_role(self):
        """Test admin role creation."""
        # Arrange & Act
        role = UserRole.ADMIN
        
        # Assert
        assert str(role) == "admin"
        assert role.value == "admin"
    
    def test_from_string_customer(self):
        """Test creating customer role from string."""
        # Arrange & Act
        role = UserRole.from_string("customer")
        
        # Assert
        assert role == UserRole.CUSTOMER
        assert str(role) == "customer"
    
    def test_from_string_vendor(self):
        """Test creating vendor role from string."""
        # Arrange & Act
        role = UserRole.from_string("vendor")
        
        # Assert
        assert role == UserRole.VENDOR
    
    def test_from_string_admin(self):
        """Test creating admin role from string."""
        # Arrange & Act
        role = UserRole.from_string("admin")
        
        # Assert
        assert role == UserRole.ADMIN
    
    def test_from_string_case_insensitive(self):
        """Test from_string is case insensitive."""
        # Arrange & Act
        role1 = UserRole.from_string("CUSTOMER")
        role2 = UserRole.from_string("Customer")
        role3 = UserRole.from_string("customer")
        
        # Assert
        assert role1 == UserRole.CUSTOMER
        assert role2 == UserRole.CUSTOMER
        assert role3 == UserRole.CUSTOMER
    
    def test_from_string_invalid_role_raises_error(self):
        """Test invalid role string raises ValueError."""
        # Arrange
        invalid_role = "invalid_role"
        
        # Act & Assert
        with pytest.raises(ValueError, match="Role không hợp lệ"):
            UserRole.from_string(invalid_role)
    
    def test_from_string_error_message_shows_valid_roles(self):
        """Test error message includes list of valid roles."""
        # Arrange
        invalid_role = "superuser"
        
        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            UserRole.from_string(invalid_role)
        
        error_message = str(exc_info.value)
        assert "customer" in error_message
        assert "vendor" in error_message
        assert "admin" in error_message
    
    def test_role_equality(self):
        """Test role equality comparison."""
        # Arrange
        role1 = UserRole.CUSTOMER
        role2 = UserRole.from_string("customer")
        role3 = UserRole.VENDOR
        
        # Assert
        assert role1 == role2
        assert role1 != role3
    
    def test_role_repr(self):
        """Test role repr shows enum name."""
        # Arrange
        role = UserRole.CUSTOMER
        
        # Act
        repr_str = repr(role)
        
        # Assert
        assert "UserRole.CUSTOMER" in repr_str
    
    def test_all_roles_have_string_values(self):
        """Test all roles can be converted to strings."""
        # Arrange
        roles = [UserRole.CUSTOMER, UserRole.VENDOR, UserRole.ADMIN]
        
        # Act & Assert
        for role in roles:
            assert isinstance(str(role), str)
            assert len(str(role)) > 0


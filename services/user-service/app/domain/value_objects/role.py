"""
Role Value Object
Enum representing user roles in the system.
"""
from enum import Enum


class UserRole(str, Enum):
    """
    User role enumeration.
    
    Business Roles:
    - CUSTOMER: Regular customer who buys products
    - VENDOR: Seller who creates and manages products
    - ADMIN: Administrator with full system access
    
    Example:
        role = UserRole.CUSTOMER
        str(role)  # "customer"
        role.value  # "customer"
    """
    
    CUSTOMER = "customer"
    VENDOR = "vendor"
    ADMIN = "admin"
    
    @classmethod
    def from_string(cls, value: str) -> "UserRole":
        """
        Create UserRole from string value.
        
        Args:
            value: String role value ("customer", "vendor", "admin")
            
        Returns:
            UserRole: Role enum
            
        Raises:
            ValueError: If value is not a valid role
        """
        try:
            return cls(value.lower())
        except ValueError:
            valid_roles = [role.value for role in cls]
            raise ValueError(
                f"Role không hợp lệ: '{value}'. "
                f"Roles hợp lệ: {', '.join(valid_roles)}"
            )
    
    def __str__(self) -> str:
        """Return role as string."""
        return self.value
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"UserRole.{self.name}"


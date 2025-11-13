"""
Email Value Object
Immutable value object representing an email address with validation.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Email:
    """
    Email value object with format validation.
    
    Business Rules:
    - Must match email regex pattern
    - Case-insensitive (stored as lowercase)
    - Immutable
    
    Example:
        email = Email("user@example.com")
        str(email)  # "user@example.com"
    """
    
    value: str
    
    # Email regex pattern from business requirements
    EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    def __post_init__(self):
        """Validate email format on initialization."""
        # Normalize to lowercase
        object.__setattr__(self, 'value', self.value.lower().strip())
        
        if not self._is_valid():
            raise ValueError(f"Email không hợp lệ: {self.value}")
    
    def _is_valid(self) -> bool:
        """
        Validate email format using regex.
        
        Returns:
            bool: True if email format is valid
        """
        if not self.value:
            return False
        
        return bool(re.match(self.EMAIL_PATTERN, self.value))
    
    def __str__(self) -> str:
        """Return email as string."""
        return self.value
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"Email('{self.value}')"


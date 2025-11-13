"""
Password Value Object
Immutable value object for password with hashing and strength validation.
"""
from dataclasses import dataclass
import bcrypt


@dataclass(frozen=True)
class Password:
    """
    Password value object with bcrypt hashing and strength validation.
    
    Business Rules:
    - Minimum 8 characters
    - At least 1 uppercase letter (A-Z)
    - At least 1 lowercase letter (a-z)
    - At least 1 digit (0-9)
    - Stored as bcrypt hash (salt rounds = 12)
    - Immutable
    
    Example:
        # Create from plain password
        password = Password.create("SecurePass123")
        
        # Verify password
        password.verify("SecurePass123")  # True
        password.verify("WrongPass")      # False
        
        # Load from existing hash
        password = Password.from_hash("$2b$12$...")
    """
    
    hashed_value: str
    
    # Salt rounds for bcrypt (from business requirements)
    SALT_ROUNDS = 12
    
    @classmethod
    def create(cls, plain_password: str) -> "Password":
        """
        Create Password from plain text password.
        Validates strength and hashes with bcrypt.
        
        Args:
            plain_password: Plain text password
            
        Returns:
            Password: Password value object with hashed value
            
        Raises:
            ValueError: If password doesn't meet strength requirements
        """
        # Validate password strength
        cls._validate_strength(plain_password)
        
        # Hash password with bcrypt
        salt = bcrypt.gensalt(rounds=cls.SALT_ROUNDS)
        hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
        
        return cls(hashed_value=hashed.decode('utf-8'))
    
    @classmethod
    def from_hash(cls, hashed: str) -> "Password":
        """
        Create Password from existing hash.
        Used when loading from database.
        
        Args:
            hashed: Bcrypt hashed password
            
        Returns:
            Password: Password value object
        """
        return cls(hashed_value=hashed)
    
    def verify(self, plain_password: str) -> bool:
        """
        Verify plain password against stored hash.
        
        Args:
            plain_password: Plain text password to verify
            
        Returns:
            bool: True if password matches
        """
        try:
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),
                self.hashed_value.encode('utf-8')
            )
        except Exception:
            return False
    
    @staticmethod
    def _validate_strength(password: str) -> None:
        """
        Validate password meets strength requirements.
        
        Business Rules:
        - Min 8 characters
        - At least 1 uppercase
        - At least 1 lowercase
        - At least 1 digit
        
        Args:
            password: Plain text password
            
        Raises:
            ValueError: If password doesn't meet requirements
        """
        if len(password) < 8:
            raise ValueError("Mật khẩu phải có ít nhất 8 ký tự")
        
        if not any(c.isupper() for c in password):
            raise ValueError("Mật khẩu phải có ít nhất 1 chữ hoa")
        
        if not any(c.islower() for c in password):
            raise ValueError("Mật khẩu phải có ít nhất 1 chữ thường")
        
        if not any(c.isdigit() for c in password):
            raise ValueError("Mật khẩu phải có ít nhất 1 số")
    
    def __repr__(self) -> str:
        """Return representation (don't expose hash)."""
        return "Password(***)"


"""
User Domain Exceptions
Custom exceptions for User domain logic.
"""


class UserDomainException(Exception):
    """Base exception for User domain errors."""
    pass


class UserAlreadyExistsException(UserDomainException):
    """
    Raised when attempting to create a user that already exists.
    
    Business Rule: Email and username must be unique.
    """
    
    def __init__(self, message: str = "User đã tồn tại"):
        self.message = message
        super().__init__(self.message)


class InvalidUserStateException(UserDomainException):
    """
    Raised when attempting invalid state transition.
    
    Example: Verifying an already verified user.
    """
    
    def __init__(self, message: str = "Trạng thái user không hợp lệ"):
        self.message = message
        super().__init__(self.message)


class UserNotFoundException(UserDomainException):
    """Raised when user is not found."""
    
    def __init__(self, message: str = "User không tồn tại"):
        self.message = message
        super().__init__(self.message)


class InvalidCredentialsException(UserDomainException):
    """
    Raised when login credentials are invalid.
    
    Business Rule: Don't reveal whether username or password is wrong.
    """
    
    def __init__(self, message: str = "Sai username hoặc mật khẩu"):
        self.message = message
        super().__init__(self.message)


class AccountDisabledException(UserDomainException):
    """Raised when attempting to use a disabled account."""
    
    def __init__(self, message: str = "Tài khoản đã bị vô hiệu hóa"):
        self.message = message
        super().__init__(self.message)


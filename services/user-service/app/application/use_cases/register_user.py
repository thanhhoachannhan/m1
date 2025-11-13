"""
Register User Use Case
Handles user registration with validation and event emission.
"""
from dataclasses import dataclass
from uuid import UUID

from ...domain.entities.user import User
from ...domain.repositories.user_repository import IUserRepository
from ...domain.exceptions.user_exceptions import UserAlreadyExistsException


@dataclass
class RegisterUserCommand:
    """
    Command for registering a new user.
    
    Input DTO containing all required registration data.
    """
    email: str
    username: str
    password: str
    first_name: str
    last_name: str
    role: str = "customer"
    phone: str | None = None


@dataclass
class RegisterUserResult:
    """
    Result of user registration.
    
    Output DTO containing created user information (without sensitive data).
    """
    user_id: UUID
    email: str
    username: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    is_verified: bool


class RegisterUserUseCase:
    """
    Use case for registering a new user.
    
    Business Logic:
    1. Check email uniqueness
    2. Check username uniqueness  
    3. Create user entity (validation happens in domain)
    4. Save user to repository
    5. Return result (events can be published by infrastructure)
    
    Example:
        use_case = RegisterUserUseCase(user_repository)
        command = RegisterUserCommand(
            email="user@example.com",
            username="johndoe",
            password="SecurePass123",
            first_name="John",
            last_name="Doe"
        )
        result = await use_case.execute(command)
    """
    
    def __init__(self, user_repository: IUserRepository):
        """
        Initialize use case with dependencies.
        
        Args:
            user_repository: Repository for user data access
        """
        self.user_repository = user_repository
    
    async def execute(self, command: RegisterUserCommand) -> RegisterUserResult:
        """
        Execute the register user use case.
        
        Args:
            command: Registration command with user data
            
        Returns:
            RegisterUserResult: Created user information
            
        Raises:
            UserAlreadyExistsException: If email or username already exists
            ValueError: If validation fails (from domain layer)
        """
        # Business Rule: Check email uniqueness
        if await self.user_repository.exists_by_email(command.email):
            raise UserAlreadyExistsException(
                f"Email {command.email} đã được sử dụng"
            )
        
        # Business Rule: Check username uniqueness
        if await self.user_repository.exists_by_username(command.username):
            raise UserAlreadyExistsException(
                f"Username {command.username} đã tồn tại"
            )
        
        # Create user entity (domain validation happens here)
        user = User.create(
            email=command.email,
            username=command.username,
            password=command.password,
            first_name=command.first_name,
            last_name=command.last_name,
            role=command.role,
            phone=command.phone
        )
        
        # Persist user (transaction boundary)
        saved_user = await self.user_repository.save(user)
        
        # Note: Domain events can be published here or in infrastructure layer
        # events = saved_user.clear_events()
        # await event_publisher.publish(events)
        
        # Return result DTO
        return RegisterUserResult(
            user_id=saved_user.id,
            email=str(saved_user.email),
            username=saved_user.username,
            first_name=saved_user.first_name,
            last_name=saved_user.last_name,
            role=str(saved_user.role),
            is_active=saved_user.is_active,
            is_verified=saved_user.is_verified
        )


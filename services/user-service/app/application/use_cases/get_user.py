"""
Get User Use Case
Handles retrieving user information.
"""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.user_repository import IUserRepository
from ...domain.exceptions.user_exceptions import UserNotFoundException


@dataclass
class GetUserQuery:
    """
    Query for getting user by ID.
    
    Input for query operation.
    """
    user_id: UUID


@dataclass
class GetUserResult:
    """
    Result of get user query.
    
    Output DTO with user information (no sensitive data).
    """
    user_id: UUID
    email: str
    username: str
    first_name: str
    last_name: str
    full_name: str
    phone: str | None
    role: str
    is_active: bool
    is_verified: bool
    created_at: str  # ISO format
    last_login: str | None  # ISO format


class GetUserByIdUseCase:
    """
    Use case for retrieving user by ID.
    
    Business Logic:
    1. Find user by ID
    2. Return user information (without password)
    
    Example:
        use_case = GetUserByIdUseCase(user_repository)
        query = GetUserQuery(user_id=uuid)
        result = await use_case.execute(query)
    """
    
    def __init__(self, user_repository: IUserRepository):
        """
        Initialize use case with dependencies.
        
        Args:
            user_repository: Repository for user data access
        """
        self.user_repository = user_repository
    
    async def execute(self, query: GetUserQuery) -> GetUserResult:
        """
        Execute the get user use case.
        
        Args:
            query: Get user query with user ID
            
        Returns:
            GetUserResult: User information
            
        Raises:
            UserNotFoundException: If user not found
        """
        # Find user
        user = await self.user_repository.find_by_id(query.user_id)
        if not user:
            raise UserNotFoundException(f"User {query.user_id} không tồn tại")
        
        # Return result (map entity to DTO)
        return GetUserResult(
            user_id=user.id,
            email=str(user.email),
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            full_name=user.full_name,
            phone=user.phone,
            role=str(user.role),
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at.isoformat(),
            last_login=user.last_login.isoformat() if user.last_login else None
        )


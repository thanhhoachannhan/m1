"""
Authentication Dependencies
FastAPI dependencies for JWT validation and user extraction.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from ...config import get_settings
from ...application.services.jwt_service import JWTService
from ...application.use_cases.get_user import GetUserByIdUseCase, GetUserQuery
from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl
from ...domain.entities.user import User
from ...domain.exceptions.user_exceptions import UserNotFoundException

# HTTP Bearer security scheme
security = HTTPBearer()

# Settings
settings = get_settings()

# JWT Service instance
jwt_service = JWTService(
    secret_key=settings.jwt_secret_key,
    algorithm=settings.jwt_algorithm,
    access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
    refresh_token_expire_days=settings.jwt_refresh_token_expire_days
)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user from JWT token.
    
    Validates JWT token and retrieves user from database.
    
    Args:
        credentials: HTTP Authorization header with Bearer token
        db: Database session
        
    Returns:
        User: Current authenticated user entity
        
    Raises:
        HTTPException 401: If token is invalid or user not found
    
    Usage:
        @router.get("/users/me")
        async def get_me(current_user: User = Depends(get_current_user)):
            return current_user
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Extract token
        token = credentials.credentials
        
        # Decode JWT token
        payload = jwt_service.decode_token(token)
        
        # Get user_id from token
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        
        user_id = UUID(user_id_str)
        
    except Exception:
        raise credentials_exception
    
    # Get user from database
    repository = UserRepositoryImpl(db)
    use_case = GetUserByIdUseCase(repository)
    
    try:
        query = GetUserQuery(user_id=user_id)
        result = await use_case.execute(query)
        
        # Convert result to User entity (for simplicity, we'll find again)
        user = await repository.find_by_id(user_id)
        if not user:
            raise credentials_exception
        
        return user
        
    except UserNotFoundException:
        raise credentials_exception


def require_role(required_role: str):
    """
    Dependency factory to require specific role.
    
    Args:
        required_role: Required role (e.g., "admin", "vendor")
        
    Returns:
        Dependency function
        
    Raises:
        HTTPException 403: If user doesn't have required role
        
    Usage:
        @router.get("/admin/users")
        async def get_all_users(
            current_user: User = Depends(require_role("admin"))
        ):
            ...
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if str(current_user.role) != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires role: {required_role}"
            )
        return current_user
    
    return role_checker


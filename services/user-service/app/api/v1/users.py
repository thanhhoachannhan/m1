"""
Users API Router
Endpoints for user profile management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl
from ...application.use_cases.update_profile import (
    UpdateProfileUseCase,
    UpdateProfileCommand
)
from ...domain.entities.user import User
from ...domain.exceptions.user_exceptions import UserNotFoundException
from ..dependencies.auth import get_current_user, require_role
from ..schemas.user_schema import UserResponse, UpdateProfileRequest

# Router
router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get authenticated user's profile information"
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's profile.
    
    Requires:
        - Valid JWT token in Authorization header
        
    Returns:
        UserResponse: User profile information
    """
    return UserResponse(
        id=str(current_user.id),
        email=str(current_user.email),
        username=current_user.username,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        full_name=current_user.full_name,
        phone=current_user.phone,
        role=str(current_user.role),
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at.isoformat(),
        updated_at=current_user.updated_at.isoformat(),
        last_login=current_user.last_login.isoformat() if current_user.last_login else None
    )


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user profile",
    description="Update authenticated user's profile information"
)
async def update_current_user_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user's profile.
    
    Requires:
        - Valid JWT token in Authorization header
        
    Args:
        request: Profile update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        UserResponse: Updated user profile
    """
    try:
        # Create use case
        repository = UserRepositoryImpl(db)
        use_case = UpdateProfileUseCase(repository)
        
        # Execute use case
        command = UpdateProfileCommand(
            user_id=current_user.id,
            first_name=request.first_name,
            last_name=request.last_name,
            phone=request.phone
        )
        
        result = await use_case.execute(command)
        
        # Get updated user
        updated_user = await repository.find_by_id(result.user_id)
        
        # Return response
        return UserResponse(
            id=str(updated_user.id),
            email=str(updated_user.email),
            username=updated_user.username,
            first_name=updated_user.first_name,
            last_name=updated_user.last_name,
            full_name=updated_user.full_name,
            phone=updated_user.phone,
            role=str(updated_user.role),
            is_active=updated_user.is_active,
            is_verified=updated_user.is_verified,
            created_at=updated_user.created_at.isoformat(),
            updated_at=updated_user.updated_at.isoformat(),
            last_login=updated_user.last_login.isoformat() if updated_user.last_login else None
        )
        
    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID (Admin only)",
    description="Get any user's profile by ID (requires admin role)"
)
async def get_user_by_id(
    user_id: str,
    current_user: User = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID (Admin only).
    
    Requires:
        - Valid JWT token with admin role
        
    Args:
        user_id: User UUID
        
    Returns:
        UserResponse: User profile information
        
    Raises:
        403 Forbidden: If not admin
        404 Not Found: If user doesn't exist
    """
    try:
        from uuid import UUID
        user_uuid = UUID(user_id)
        
        repository = UserRepositoryImpl(db)
        user = await repository.find_by_id(user_uuid)
        
        if not user:
            raise UserNotFoundException(f"User {user_id} không tồn tại")
        
        return UserResponse(
            id=str(user.id),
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
            updated_at=user.updated_at.isoformat(),
            last_login=user.last_login.isoformat() if user.last_login else None
        )
        
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )
    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


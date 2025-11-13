"""
Update Profile Use Case
Handles user profile updates.
"""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.user_repository import IUserRepository
from ...domain.exceptions.user_exceptions import UserNotFoundException


@dataclass
class UpdateProfileCommand:
    """
    Command for updating user profile.
    
    Input DTO with fields to update (all optional).
    """
    user_id: UUID
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None


@dataclass
class UpdateProfileResult:
    """
    Result of profile update.
    
    Output DTO with updated user information.
    """
    user_id: UUID
    first_name: str
    last_name: str
    phone: str | None
    updated_at: str  # ISO format datetime


class UpdateProfileUseCase:
    """
    Use case for updating user profile.
    
    Business Logic:
    1. Find user by ID
    2. Update profile fields (domain method)
    3. Save user
    4. Return updated profile
    
    Example:
        use_case = UpdateProfileUseCase(user_repository)
        command = UpdateProfileCommand(
            user_id=user_id,
            first_name="Jane",
            phone="+84901234567"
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
    
    async def execute(self, command: UpdateProfileCommand) -> UpdateProfileResult:
        """
        Execute the update profile use case.
        
        Args:
            command: Update profile command with new data
            
        Returns:
            UpdateProfileResult: Updated profile information
            
        Raises:
            UserNotFoundException: If user not found
        """
        # Find user
        user = await self.user_repository.find_by_id(command.user_id)
        if not user:
            raise UserNotFoundException(f"User {command.user_id} không tồn tại")
        
        # Update profile (domain business logic)
        user.update_profile(
            first_name=command.first_name,
            last_name=command.last_name,
            phone=command.phone
        )
        
        # Save updated user
        updated_user = await self.user_repository.save(user)
        
        # Return result
        return UpdateProfileResult(
            user_id=updated_user.id,
            first_name=updated_user.first_name,
            last_name=updated_user.last_name,
            phone=updated_user.phone,
            updated_at=updated_user.updated_at.isoformat()
        )


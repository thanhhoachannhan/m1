"""
User Repository Interface
Abstract repository defining data access operations for User aggregate.
"""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.user import User


class IUserRepository(ABC):
    """
    Repository interface for User aggregate.
    
    This is defined in the Domain layer but implemented in Infrastructure.
    Follows Repository Pattern and Dependency Inversion Principle.
    
    The implementation will handle:
    - Entity ↔ ORM Model mapping
    - Database operations
    - Transaction management
    """
    
    @abstractmethod
    async def save(self, user: User) -> User:
        """
        Save (create or update) a user.
        
        Args:
            user: User entity to save
            
        Returns:
            User: Saved user entity with updated fields
            
        Raises:
            UserAlreadyExistsException: If email/username already exists
        """
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """
        Find user by ID.
        
        Args:
            user_id: User UUID
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email address.
        
        Args:
            email: Email address (case-insensitive)
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_by_username(self, username: str) -> Optional[User]:
        """
        Find user by username.
        
        Args:
            username: Username (case-insensitive)
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """
        Check if user exists with given email.
        
        Args:
            email: Email address
            
        Returns:
            bool: True if exists
        """
        pass
    
    @abstractmethod
    async def exists_by_username(self, username: str) -> bool:
        """
        Check if user exists with given username.
        
        Args:
            username: Username
            
        Returns:
            bool: True if exists
        """
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """
        Delete user by ID.
        
        Args:
            user_id: User UUID
        """
        pass
    
    @abstractmethod
    async def find_by_role(self, role: str, limit: int = 100, offset: int = 0) -> list[User]:
        """
        Find users by role with pagination.
        
        Args:
            role: User role ("customer", "vendor", "admin")
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            list[User]: List of users
        """
        pass


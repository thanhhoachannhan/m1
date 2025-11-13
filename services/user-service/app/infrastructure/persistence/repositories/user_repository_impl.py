"""
User Repository Implementation
Implements IUserRepository interface with SQLAlchemy.
"""
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ....domain.entities.user import User
from ....domain.repositories.user_repository import IUserRepository
from ....domain.value_objects.email import Email
from ....domain.value_objects.password import Password
from ....domain.value_objects.role import UserRole
from ..models.user_model import UserModel


class UserRepositoryImpl(IUserRepository):
    """
    Implementation of IUserRepository using SQLAlchemy.
    
    Responsibilities:
    - Persist User entities to database
    - Convert between Domain Entity (User) and ORM Model (UserModel)
    - Execute database queries
    
    Example:
        async with AsyncSessionLocal() as session:
            repository = UserRepositoryImpl(session)
            user = await repository.find_by_email("user@example.com")
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self.session = session
    
    async def save(self, user: User) -> User:
        """
        Save (create or update) a user.
        
        Args:
            user: User entity to save
            
        Returns:
            User: Saved user entity
        """
        # Check if user exists
        existing = await self.session.get(UserModel, user.id)
        
        if existing:
            # Update existing user
            self._update_model_from_entity(existing, user)
            model = existing
        else:
            # Create new user
            model = self._entity_to_model(user)
            self.session.add(model)
        
        await self.session.flush()
        await self.session.refresh(model)
        
        # Convert back to entity
        return self._model_to_entity(model)
    
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """
        Find user by ID.
        
        Args:
            user_id: User UUID
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        model = await self.session.get(UserModel, user_id)
        return self._model_to_entity(model) if model else None
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email address.
        
        Args:
            email: Email address (case-insensitive)
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        email_lower = email.lower()
        stmt = select(UserModel).where(UserModel.email == email_lower)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def find_by_username(self, username: str) -> Optional[User]:
        """
        Find user by username.
        
        Args:
            username: Username (case-insensitive)
            
        Returns:
            Optional[User]: User if found, None otherwise
        """
        username_lower = username.lower()
        stmt = select(UserModel).where(UserModel.username == username_lower)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None
    
    async def exists_by_email(self, email: str) -> bool:
        """
        Check if user exists with given email.
        
        Args:
            email: Email address
            
        Returns:
            bool: True if exists
        """
        email_lower = email.lower()
        stmt = select(UserModel.id).where(UserModel.email == email_lower)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    async def exists_by_username(self, username: str) -> bool:
        """
        Check if user exists with given username.
        
        Args:
            username: Username
            
        Returns:
            bool: True if exists
        """
        username_lower = username.lower()
        stmt = select(UserModel.id).where(UserModel.username == username_lower)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    async def delete(self, user_id: UUID) -> None:
        """
        Delete user by ID.
        
        Args:
            user_id: User UUID
        """
        model = await self.session.get(UserModel, user_id)
        if model:
            await self.session.delete(model)
            await self.session.flush()
    
    async def find_by_role(
        self,
        role: str,
        limit: int = 100,
        offset: int = 0
    ) -> list[User]:
        """
        Find users by role with pagination.
        
        Args:
            role: User role
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            list[User]: List of users
        """
        stmt = (
            select(UserModel)
            .where(UserModel.role == role)
            .limit(limit)
            .offset(offset)
            .order_by(UserModel.created_at.desc())
        )
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]
    
    # ========== Mapping Methods ==========
    
    def _entity_to_model(self, user: User) -> UserModel:
        """
        Convert Domain Entity to ORM Model.
        
        Args:
            user: User entity
            
        Returns:
            UserModel: ORM model
        """
        return UserModel(
            id=user.id,
            email=str(user.email),
            username=user.username,
            password_hash=user.password.hashed_value,
            first_name=user.first_name,
            last_name=user.last_name,
            phone=user.phone,
            role=str(user.role),
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login
        )
    
    def _update_model_from_entity(self, model: UserModel, user: User) -> None:
        """
        Update ORM Model from Domain Entity.
        
        Args:
            model: ORM model to update
            user: User entity with new data
        """
        model.email = str(user.email)
        model.username = user.username
        model.password_hash = user.password.hashed_value
        model.first_name = user.first_name
        model.last_name = user.last_name
        model.phone = user.phone
        model.role = str(user.role)
        model.is_active = user.is_active
        model.is_verified = user.is_verified
        model.updated_at = user.updated_at
        model.last_login = user.last_login
    
    def _model_to_entity(self, model: UserModel) -> User:
        """
        Convert ORM Model to Domain Entity.
        
        Args:
            model: ORM model
            
        Returns:
            User: Domain entity
        """
        # Reconstruct Value Objects
        email_vo = Email(model.email)
        password_vo = Password.from_hash(model.password_hash)
        role_vo = UserRole.from_string(model.role)
        
        # Create User entity (bypass factory method to preserve all data)
        return User(
            id=model.id,
            email=email_vo,
            username=model.username,
            password=password_vo,
            first_name=model.first_name,
            last_name=model.last_name,
            phone=model.phone,
            role=role_vo,
            is_active=model.is_active,
            is_verified=model.is_verified,
            created_at=model.created_at,
            updated_at=model.updated_at,
            last_login=model.last_login
        )


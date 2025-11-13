"""
User Entity (Aggregate Root)
Rich domain model with business logic.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4

from ..value_objects.email import Email
from ..value_objects.password import Password
from ..value_objects.role import UserRole
from ..events.user_events import UserRegisteredEvent, UserVerifiedEvent, UserProfileUpdatedEvent
from ..exceptions.user_exceptions import InvalidUserStateException


@dataclass
class User:
    """
    User entity representing a user in the system.
    
    This is a rich domain model containing business logic.
    
    Business Rules:
    - Email and username must be unique (validated at repository level)
    - is_verified starts as False
    - is_active starts as True
    - Password is hashed with bcrypt
    - Events are collected for publishing
    
    Example:
        # Create new user
        user = User.create(
            email="user@example.com",
            username="john_doe",
            password="SecurePass123",
            first_name="John",
            last_name="Doe",
            role="customer"
        )
        
        # Verify email
        user.verify_email()
        
        # Update profile
        user.update_profile(first_name="Jane", phone="+84901234567")
    """
    
    # Value Objects (required fields first)
    email: Email
    password: Password
    role: UserRole
    
    # Basic Info (required fields)
    username: str
    first_name: str
    last_name: str
    
    # Identity (with default)
    id: UUID = field(default_factory=uuid4)
    
    # Optional fields
    phone: Optional[str] = None
    
    # Status (with defaults)
    is_active: bool = True
    is_verified: bool = False
    
    # Timestamps (with defaults)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
    # Domain Events (not persisted)
    _events: List = field(default_factory=list, repr=False, compare=False)
    
    @classmethod
    def create(
        cls,
        email: str,
        username: str,
        password: str,
        first_name: str,
        last_name: str,
        role: str = "customer",
        phone: Optional[str] = None
    ) -> "User":
        """
        Factory method to create a new user.
        
        Business Logic:
        - Validates and creates Value Objects
        - Hashes password
        - Sets default values
        - Emits UserRegisteredEvent
        
        Args:
            email: User email address
            username: Unique username
            password: Plain text password (will be hashed)
            first_name: First name
            last_name: Last name
            role: User role (default: "customer")
            phone: Optional phone number
            
        Returns:
            User: New user entity
            
        Raises:
            ValueError: If validation fails
        """
        # Create value objects (validation happens here)
        email_vo = Email(email)
        password_vo = Password.create(password)
        role_vo = UserRole.from_string(role)
        
        # Normalize username
        username = username.lower().strip()
        
        # Validate username format
        if len(username) < 3 or len(username) > 100:
            raise ValueError("Username phải có từ 3-100 ký tự")
        
        # Create user
        user = cls(
            email=email_vo,
            username=username,
            password=password_vo,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            role=role_vo,
            is_active=True,
            is_verified=False
        )
        
        # Emit domain event
        user._add_event(UserRegisteredEvent(
            user_id=user.id,
            email=str(user.email),
            username=user.username,
            role=str(user.role)
        ))
        
        return user
    
    def verify_email(self) -> None:
        """
        Verify user's email address.
        
        Business Rule: Can only verify once.
        
        Raises:
            InvalidUserStateException: If already verified
        """
        if self.is_verified:
            raise InvalidUserStateException("Email đã được xác thực rồi")
        
        self.is_verified = True
        self.updated_at = datetime.utcnow()
        
        # Emit event
        self._add_event(UserVerifiedEvent(
            user_id=self.id,
            email=str(self.email)
        ))
    
    def update_profile(
        self,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone: Optional[str] = None
    ) -> None:
        """
        Update user profile information.
        
        Args:
            first_name: New first name
            last_name: New last name
            phone: New phone number
        """
        updated_fields = {}
        
        if first_name is not None:
            self.first_name = first_name
            updated_fields["first_name"] = first_name
        
        if last_name is not None:
            self.last_name = last_name
            updated_fields["last_name"] = last_name
        
        if phone is not None:
            self.phone = phone
            updated_fields["phone"] = phone
        
        if updated_fields:
            self.updated_at = datetime.utcnow()
            
            # Emit event
            self._add_event(UserProfileUpdatedEvent(
                user_id=self.id,
                updated_fields=updated_fields
            ))
    
    def change_password(self, new_password: str) -> None:
        """
        Change user password.
        
        Args:
            new_password: New plain text password
            
        Raises:
            ValueError: If password validation fails
        """
        self.password = Password.create(new_password)
        self.updated_at = datetime.utcnow()
    
    def deactivate(self) -> None:
        """Deactivate user account."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def activate(self) -> None:
        """Activate user account."""
        self.is_active = True
        self.updated_at = datetime.utcnow()
    
    def record_login(self) -> None:
        """Record successful login timestamp."""
        self.last_login = datetime.utcnow()
    
    @property
    def full_name(self) -> str:
        """Get user's full name."""
        return f"{self.first_name} {self.last_name}"
    
    def _add_event(self, event) -> None:
        """Add domain event to internal event list."""
        self._events.append(event)
    
    def clear_events(self) -> List:
        """
        Get and clear domain events.
        
        Returns:
            List: List of domain events
        """
        events = self._events.copy()
        self._events.clear()
        return events
    
    def __repr__(self) -> str:
        """Return string representation."""
        return f"User(id={self.id}, username='{self.username}', email='{self.email}')"


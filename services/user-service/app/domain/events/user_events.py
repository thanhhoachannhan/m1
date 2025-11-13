"""
User Domain Events
Events representing things that happened in the User domain.
"""
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass(frozen=True)
class UserRegisteredEvent:
    """
    Event emitted when a new user registers.
    
    This event triggers:
    - Email verification notification
    - Welcome email
    - Analytics tracking
    
    Routing key: "user.registered"
    """
    
    user_id: UUID
    email: str
    username: str
    role: str
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        """Convert event to dictionary for serialization."""
        return {
            "event_id": str(self.event_id),
            "event_type": "user.registered",
            "user_id": str(self.user_id),
            "email": self.email,
            "username": self.username,
            "role": self.role,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass(frozen=True)
class UserVerifiedEvent:
    """
    Event emitted when user verifies their email.
    
    This event triggers:
    - Account activation
    - Welcome email with getting started guide
    
    Routing key: "user.verified"
    """
    
    user_id: UUID
    email: str
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        """Convert event to dictionary for serialization."""
        return {
            "event_id": str(self.event_id),
            "event_type": "user.verified",
            "user_id": str(self.user_id),
            "email": self.email,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass(frozen=True)
class UserProfileUpdatedEvent:
    """
    Event emitted when user updates their profile.
    
    Routing key: "user.profile.updated"
    """
    
    user_id: UUID
    updated_fields: dict
    event_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        """Convert event to dictionary for serialization."""
        return {
            "event_id": str(self.event_id),
            "event_type": "user.profile.updated",
            "user_id": str(self.user_id),
            "updated_fields": self.updated_fields,
            "timestamp": self.timestamp.isoformat()
        }


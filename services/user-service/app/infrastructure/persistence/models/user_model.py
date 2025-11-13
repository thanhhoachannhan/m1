"""
User ORM Model
SQLAlchemy model for users table.
"""
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from ..database import Base


class UserModel(Base):
    """
    SQLAlchemy model for users table.
    
    This is separate from Domain Entity (User).
    Mapping between UserModel and User Entity happens in Repository.
    """
    
    __tablename__ = "users"
    
    # Primary Key
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False
    )
    
    # Authentication
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )
    username = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )
    password_hash = Column(
        String(255),
        nullable=False
    )
    
    # Profile Information
    first_name = Column(String(100))
    last_name = Column(String(100))
    phone = Column(String(20))
    
    # Role & Status
    role = Column(
        String(20),
        nullable=False,
        default="customer",
        index=True
    )
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False
    )
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    last_login = Column(
        DateTime(timezone=True),
        nullable=True
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<UserModel(id={self.id}, username='{self.username}', role='{self.role}')>"


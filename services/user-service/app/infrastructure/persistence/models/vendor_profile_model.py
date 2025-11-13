"""
Vendor Profile ORM Model
SQLAlchemy model for vendor_profiles table.
"""
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from ..database import Base


class VendorProfileModel(Base):
    """
    SQLAlchemy model for vendor_profiles table.
    
    1:1 relationship with UserModel.
    """
    
    __tablename__ = "vendor_profiles"
    
    # Primary Key
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False
    )
    
    # Foreign Key to users
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    
    # Business Information
    business_name = Column(
        String(255),
        nullable=False
    )
    business_address = Column(Text)
    tax_id = Column(
        String(50),
        unique=True,
        index=True
    )
    
    # Banking Information
    bank_account = Column(String(100))
    bank_name = Column(String(100))
    
    # Verification
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True
    )
    verification_notes = Column(Text)
    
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
    
    # Relationship (optional, for eager loading)
    # user = relationship("UserModel", backref="vendor_profile")
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<VendorProfileModel(id={self.id}, business_name='{self.business_name}')>"


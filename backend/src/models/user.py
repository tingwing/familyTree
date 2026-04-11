"""
User model and related schemas
"""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, DateTime, String, Text, func, Integer, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship

from src.db.connection import Base
import enum


class UserRole(str, enum.Enum):
    """User roles for RBAC"""
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class SubscriptionTier(str, enum.Enum):
    """Subscription tiers for SaaS features"""
    FREE = "free"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


class User(Base):
    """User model representing platform users."""

    __tablename__ = "users"

    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Basic fields
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)  # Store bcrypt hash
    username = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    name = Column(String(255), nullable=True)  # Display name (optional)
    phone = Column(String(20), nullable=True)
    avatar_url = Column(Text, nullable=True)

    # Subscription fields
    subscription_tier = Column(
        String(20),
        default=SubscriptionTier.FREE,
        nullable=False
    )
    subscription_expires_at = Column(DateTime(timezone=True), nullable=True)

    # Audit fields
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow())
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow(), onupdate=lambda: datetime.utcnow())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Optimistic locking
    version = Column(Integer, default=0, nullable=False)

    # Relationships
    # family_trees = relationship("FamilyTree", back_populates="owner", lazy="dynamic")
    # Note: back_populates are defined in the referenced models to avoid circular dependency issues
    pass

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, name={self.name})>"

    def is_active(self) -> bool:
        """Check if user account is active (not soft deleted)."""
        return self.deleted_at is None

    def is_subscription_active(self) -> bool:
        """Check if user subscription is currently active."""
        if self.subscription_expires_at is None:
            return self.subscription_tier == SubscriptionTier.FREE
        return self.subscription_expires_at > datetime.utcnow()

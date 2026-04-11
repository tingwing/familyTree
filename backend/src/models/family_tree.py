"""
FamilyTree model and related schemas
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    String,
    Text,
    func,
    Integer,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import uuid
import enum

from src.db.connection import Base


class PrivacyLevel(str, enum.Enum):
    """Privacy levels for family trees"""
    PRIVATE = "private"
    FAMILY_ONLY = "family_only"
    PUBLIC = "public"


class FamilyTree(Base):
    """FamilyTree model representing a genealogy tree."""

    __tablename__ = "family_trees"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    family_name = Column(String(255), nullable=True)  # 家族姓氏/名称
    family_origin = Column(String(255), nullable=True)  # 家族籍贯/起源地

    # Owner and permissions
    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # Privacy settings
    privacy_level = Column(
        String(50),
        nullable=False,
        default=PrivacyLevel.PRIVATE
    )
    allow_search = Column(Boolean, default=False, nullable=False)
    allow_join_requests = Column(Boolean, default=True, nullable=False)

    # Statistics
    member_count = Column(Integer, default=0, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    # Note: backref is defined in User model to avoid circular dependency
    pass

    def __repr__(self) -> str:
        return f"<FamilyTree(id={self.id}, name={self.name}, owner_id={self.owner_id})>"

    def is_public(self) -> bool:
        """Check if family tree is publicly searchable"""
        return self.privacy_level == "public" or self.allow_search

    def can_join_via_request(self) -> bool:
        """Check if users can request to join this family tree"""
        return (
            self.privacy_level in ["public", "family_only"]
            and self.allow_join_requests
        )

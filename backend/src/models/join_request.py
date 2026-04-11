"""
JoinRequest model and related schemas
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SQLEnum,
    String,
    Text,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import uuid
import enum

from src.db.connection import Base


class JoinRequestStatus(str, enum.Enum):
    """Status of join requests"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class JoinRequest(Base):
    """JoinRequest model representing a user's request to join a family tree."""

    __tablename__ = "join_requests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # Request details
    status = Column(SQLEnum(JoinRequestStatus), nullable=False, default=JoinRequestStatus.PENDING)

    # User-provided information
    relationship_description = Column(String(500), nullable=True)  # How user is related
    message = Column(Text, nullable=True)  # Additional message to admin

    # Approval/rejection details
    approved_by = Column(String(36), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(String(500), nullable=True)

    # Assigned role after approval
    assigned_role = Column(String(50), nullable=True)  # Role after approval

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    # Note: relationship("FamilyTree") commented out to avoid circular import issues
    # family_tree = relationship("FamilyTree", backref="join_requests")
    user = relationship("User", foreign_keys=[user_id])

    def __repr__(self) -> str:
        return (f"<JoinRequest(id={self.id}, "
                f"user_id={self.user_id}, "
                f"family_tree_id={self.family_tree_id}, "
                f"status={self.status})>")

    def is_pending(self) -> bool:
        """Check if request is pending"""
        return self.status == JoinRequestStatus.PENDING

    def is_approved(self) -> bool:
        """Check if request is approved"""
        return self.status == JoinRequestStatus.APPROVED

    def is_rejected(self) -> bool:
        """Check if request is rejected"""
        return self.status == JoinRequestStatus.REJECTED

    def can_be_reviewed(self) -> bool:
        """Check if request can be reviewed (not already processed)"""
        return self.status == JoinRequestStatus.PENDING

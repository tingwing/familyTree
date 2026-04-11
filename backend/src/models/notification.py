"""
Notification model
"""

from sqlalchemy import Column, String, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from src.db.connection import Base


class NotificationType(str, enum.Enum):
    """Notification type enumeration"""
    JOIN_REQUEST_RECEIVED = "join_request_received"
    JOIN_REQUEST_APPROVED = "join_request_approved"
    JOIN_REQUEST_REJECTED = "join_request_rejected"
    ROLE_CHANGED = "role_changed"
    MEMBER_ADDED = "member_added"
    MEMBER_UPDATED = "member_updated"
    MEMBER_REMOVED = "member_removed"
    FAMILY_TREE_DELETED = "family_tree_deleted"
    FAMILY_TREE_UPDATED = "family_tree_updated"
    SYSTEM = "system"


class NotificationStatus(str, enum.Enum):
    """Notification status enumeration"""
    UNREAD = "unread"
    READ = "read"
    ARCHIVED = "archived"


class Notification(Base):
    """
    Notification model for in-app notifications.
    """
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # Notification content
    notification_type = Column(SQLEnum(NotificationType), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)

    # Related entity (optional)
    related_id = Column(String(36), nullable=True, index=True)
    related_type = Column(String(50), nullable=True)

    # Status tracking
    status = Column(
        SQLEnum(NotificationStatus),
        nullable=False,
        default=NotificationStatus.UNREAD,
        index=True
    )
    read_at = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])

    __table_args__ = (
        {"comment": "In-app notifications for users"},
    )

    def __repr__(self):
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.notification_type}, status={self.status})>"

    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "notification_type": self.notification_type.value,
            "title": self.title,
            "message": self.message,
            "related_id": str(self.related_id) if self.related_id else None,
            "related_type": self.related_type,
            "status": self.status.value,
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def mark_as_read(self):
        """Mark notification as read"""
        if self.status != NotificationStatus.READ:
            self.status = NotificationStatus.READ
            self.read_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()

    def archive(self):
        """Archive notification"""
        self.status = NotificationStatus.ARCHIVED
        self.updated_at = datetime.utcnow()

    @property
    def is_unread(self) -> bool:
        """Check if notification is unread"""
        return self.status == NotificationStatus.UNREAD

    @property
    def is_read(self) -> bool:
        """Check if notification is read"""
        return self.status == NotificationStatus.READ

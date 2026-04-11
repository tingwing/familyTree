"""
AuditLog model for tracking system operations
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column,
    DateTime,
    Enum as SQLEnum,
    String,
    Text,
    func,
    Integer,
    Boolean,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import uuid
import enum

from src.db.connection import Base


class AuditAction(str, enum.Enum):
    """Types of auditable actions"""
    # User actions
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_REGISTER = "user_register"
    USER_PASSWORD_CHANGE = "user_password_change"
    USER_EMAIL_CHANGE = "user_email_change"

    # Family tree actions
    FAMILY_TREE_CREATE = "family_tree_create"
    FAMILY_TREE_UPDATE = "family_tree_update"
    FAMILY_TREE_DELETE = "family_tree_delete"
    FAMILY_TREE_EXPORT = "family_tree_export"

    # Member actions
    MEMBER_CREATE = "member_create"
    MEMBER_UPDATE = "member_update"
    MEMBER_DELETE = "member_delete"
    MEMBER_RELATIONSHIP_ADD = "member_relationship_add"
    MEMBER_RELATIONSHIP_REMOVE = "member_relationship_remove"

    # Join request actions
    JOIN_REQUEST_SUBMIT = "join_request_submit"
    JOIN_REQUEST_APPROVE = "join_request_approve"
    JOIN_REQUEST_REJECT = "join_request_reject"

    # Permission actions
    PERMISSION_GRANT = "permission_grant"
    PERMISSION_REVOKE = "permission_revoke"
    ROLE_CHANGE = "role_change"

    # System actions
    SYSTEM_ERROR = "system_error"
    SYSTEM_WARNING = "system_warning"
    DATA_EXPORT = "data_export"


class AuditLog(Base):
    """AuditLog model for tracking system operations."""

    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Who performed the action
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    user_email = Column(String(255), nullable=True)
    user_ip = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)

    # What was done
    action_type = Column(SQLEnum(AuditAction), nullable=False, index=True)
    resource_type = Column(String(100), nullable=True)  # e.g., "family_tree", "member"
    resource_id = Column(String(36), nullable=True)  # ID of affected resource
    resource_name = Column(String(255), nullable=True)  # Name of affected resource

    # Details
    action_details = Column(Text, nullable=True)
    changes = Column(Text, nullable=True)  # JSON string of changes

    # Status
    success = Column(Boolean, default=True, nullable=False)
    error_message = Column(Text, nullable=True)
    error_code = Column(String(50), nullable=True)

    # Performance tracking
    execution_time_ms = Column(Integer, nullable=True)  # Execution time in milliseconds

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])

    def __repr__(self) -> str:
        return (f"<AuditLog(id={self.id}, "
                f"user_id={self.user_id}, "
                f"action={self.action_type}, "
                f"resource={self.resource_type}/{self.resource_id}, "
                f"success={self.success})>")

    @staticmethod
    def log_action(
        user_id: Optional[str],
        action: AuditAction,
        resource_type: str,
        resource_id: Optional[str],
        success: bool = True,
        error_message: Optional[str] = None,
        changes: Optional[str] = None,
    ) -> "AuditLog":
        """Helper method to create audit log entry"""
        return AuditLog(
            user_id=user_id,
            action_type=action,
            resource_type=resource_type,
            resource_id=resource_id,
            success=success,
            error_message=error_message,
            changes=changes,
        )

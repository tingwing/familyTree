"""
User Family Tree Role model
"""

from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from src.db.connection import Base


class UserRole(str, enum.Enum):
    """User role enumeration for family tree access"""
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"
    GUEST = "guest"


class UserFamilyTreeRole(Base):
    """
    User Family Tree Role model for managing user permissions on family trees.
    """
    __tablename__ = "user_family_tree_roles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)

    # Role assignment
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.VIEWER, index=True)

    # Assignment metadata
    assigned_by = Column(String(36), ForeignKey("users.id"), nullable=True)  # User who assigned this role
    assigned_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    # Note: family_tree relationship commented out to avoid circular import issues
    # family_tree = relationship("FamilyTree", foreign_keys=[family_tree_id], backref="user_roles")
    assigned_by_user = relationship("User", foreign_keys=[assigned_by])

    # Unique constraint: one role per user per family tree
    __table_args__ = (
        {"comment": "User roles for family tree access control"},
    )

    def __repr__(self):
        return f"<UserFamilyTreeRole(user_id={self.user_id}, family_tree_id={self.family_tree_id}, role={self.role})>"

    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "family_tree_id": str(self.family_tree_id),
            "role": self.role.value,
            "assigned_by": str(self.assigned_by) if self.assigned_by else None,
            "assigned_at": self.assigned_at.isoformat(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def update_role(self, new_role: UserRole, assigned_by: str):
        """Update user role"""
        self.role = new_role
        self.assigned_by = assigned_by
        self.assigned_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    @property
    def can_edit(self) -> bool:
        """Check if user has edit permission"""
        return self.role in [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR]

    @property
    def can_delete(self) -> bool:
        """Check if user has delete permission"""
        return self.role in [UserRole.OWNER, UserRole.ADMIN]

    @property
    def can_manage_permissions(self) -> bool:
        """Check if user can manage other users' permissions"""
        return self.role in [UserRole.OWNER, UserRole.ADMIN]

    @property
    def can_approve_join_requests(self) -> bool:
        """Check if user can approve join requests"""
        return self.role in [UserRole.OWNER, UserRole.ADMIN]

    @property
    def can_export(self) -> bool:
        """Check if user can export family tree"""
        return self.role in [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER]

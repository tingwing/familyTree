"""
Permission service for managing user permissions on family trees
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from src.models.user_family_tree_role import UserFamilyTreeRole, UserRole

class PermissionService:
    """Service for managing user permissions on family trees."""

    # Operation-level permissions
    OPERATION_PERMISSIONS = {
        # Family tree operations
        "create_family_tree": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],
        "edit_family_tree": [UserRole.OWNER, UserRole.ADMIN],
        "delete_family_tree": [UserRole.OWNER],

        # Member operations
        "add_member": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],
        "edit_member": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],
        "delete_member": [UserRole.OWNER, UserRole.ADMIN],
        "view_member": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],

        # Relationship operations
        "add_relationship": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],
        "edit_relationship": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],
        "delete_relationship": [UserRole.OWNER, UserRole.ADMIN],
        "view_relationship": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],

        # Visualization operations
        "read_family_tree": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],
        "export": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER],

        # History operations
        "read_history": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],
        "edit_history": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],

        # Permission management
        "manage_permissions": [UserRole.OWNER, UserRole.ADMIN],
        "view_permissions": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER],

        # Join request management
        "manage_join_requests": [UserRole.OWNER, UserRole.ADMIN],
        "submit_join_request": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],
    }

    @staticmethod
    def get_user_role(
        db: Session,
        user_id: str,
        family_tree_id: str,
    ) -> Optional[UserRole]:
        """
        Get user's role for a family tree.

        Args:
            db: Database session
            user_id: User ID
            family_tree_id: Family tree ID

        Returns:
            Optional[UserRole]: User's role or None if not a member
        """
        user_role = (
            db.query(UserFamilyTreeRole)
            .filter_by(
                user_id=user_id,
                family_tree_id=family_tree_id,
            )
            .first()
        )
        return user_role.role if user_role else None

    @staticmethod
    def check_permission(
        db: Session,
        user_id: str,
        family_tree_id: str,
        operation: str,
    ) -> bool:
        """
        Check if user has permission for an operation.

        Args:
            db: Database session
            user_id: User ID
            family_tree_id: Family tree ID
            operation: Operation to check

        Returns:
            bool: True if user has permission, False otherwise
        """
        # Get user's role
        role = PermissionService.get_user_role(db, user_id, family_tree_id)

        if not role:
            # User is not a member of this family tree
            return False

        # Get required roles for this operation
        required_roles = PermissionService.OPERATION_PERMISSIONS.get(operation, [])

        # Check if user's role has required permission
        return role in required_roles

    @staticmethod
    def can_perform_action(
        db: Session,
        user_id: str,
        family_tree_id: str,
        action: str,
    ) -> tuple[bool, Optional[str]]:
        """
        Check if user can perform an action and provide reason if not.

        Args:
            db: Database session
            user_id: User ID
            family_tree_id: Family tree ID
            action: Action to perform

        Returns:
            tuple[bool, Optional[str]]: (can_perform, error_message)
        """
        # Get user's role
        role = PermissionService.get_user_role(db, user_id, family_tree_id)

        if not role:
            return False, "You are not a member of this family tree"

        # Get required roles for this action
        required_roles = PermissionService.OPERATION_PERMISSIONS.get(action, [])

        # Check if user's role has required permission
        if role in required_roles:
            return True, None
        else:
            return False, f"Insufficient permissions. Required role: {required_roles[0].value if required_roles else 'admin'}"

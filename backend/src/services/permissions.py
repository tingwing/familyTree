"""
Permission service for managing user permissions on family trees
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from backend.src.models.user_family_tree_role import UserFamilyTreeRole, UserRole


class PermissionService:
    """Service for managing user permissions on family trees"""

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

        # History operations
        "view_history": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER, UserRole.GUEST],
        "edit_history": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],

        # Export operations
        "export": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER],

        # Permission management
        "manage_permissions": [UserRole.OWNER, UserRole.ADMIN],
        "view_permissions": [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR],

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
            # User is not a member of the family tree
            return False

        # Check if operation requires specific role
        allowed_roles = PermissionService.OPERATION_PERMISSIONS.get(operation)

        if not allowed_roles:
            # Operation not defined, deny by default
            return False

        return role in allowed_roles

    @staticmethod
    def assign_role(
        db: Session,
        family_tree_id: str,
        user_id: str,
        role: UserRole,
        assigned_by: str,
    ) -> UserFamilyTreeRole:
        """
        Assign or update user's role for a family tree.

        Args:
            db: Database session
            family_tree_id: Family tree ID
            user_id: User ID to assign role to
            role: Role to assign
            assigned_by: User ID assigning the role

        Returns:
            UserFamilyTreeRole: Created or updated user role
        """
        # Check if user role already exists
        existing_role = (
            db.query(UserFamilyTreeRole)
            .filter_by(
                user_id=user_id,
                family_tree_id=family_tree_id,
            )
            .first()
        )

        if existing_role:
            # Update existing role
            existing_role.update_role(role, assigned_by)
            db.commit()
            db.refresh(existing_role)
            return existing_role
        else:
            # Create new role assignment
            user_role = UserFamilyTreeRole(
                user_id=user_id,
                family_tree_id=family_tree_id,
                role=role,
                assigned_by=assigned_by,
            )
            db.add(user_role)
            db.commit()
            db.refresh(user_role)
            return user_role

    @staticmethod
    def revoke_role(
        db: Session,
        family_tree_id: str,
        user_id: str,
    ) -> None:
        """
        Revoke user's role for a family tree.

        Args:
            db: Database session
            family_tree_id: Family tree ID
            user_id: User ID to revoke role from
        """
        user_role = (
            db.query(UserFamilyTreeRole)
            .filter_by(
                user_id=user_id,
                family_tree_id=family_tree_id,
            )
            .first()
        )

        if user_role:
            db.delete(user_role)
            db.commit()

    @staticmethod
    def get_family_tree_members(
        db: Session,
        family_tree_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> List[UserFamilyTreeRole]:
        """
        Get all members of a family tree with their roles.

        Args:
            db: Database session
            family_tree_id: Family tree ID
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[UserFamilyTreeRole]: List of user roles
        """
        return (
            db.query(UserFamilyTreeRole)
            .filter_by(family_tree_id=family_tree_id)
            .order_by(UserFamilyTreeRole.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_user_family_trees(
        db: Session,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> List[UserFamilyTreeRole]:
        """
        Get all family trees a user has access to.

        Args:
            db: Database session
            user_id: User ID
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[UserFamilyTreeRole]: List of user family tree roles
        """
        return (
            db.query(UserFamilyTreeRole)
            .filter_by(user_id=user_id)
            .order_by(UserFamilyTreeRole.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_user_permissions(
        db: Session,
        user_id: str,
        family_tree_id: str,
    ) -> List[str]:
        """
        Get all operations a user can perform on a family tree.

        Args:
            db: Database session
            user_id: User ID
            family_tree_id: Family tree ID

        Returns:
            List[str]: List of allowed operations
        """
        role = PermissionService.get_user_role(db, user_id, family_tree_id)

        if not role:
            return []

        # Get all operations the role can perform
        allowed_operations = []
        for operation, allowed_roles in PermissionService.OPERATION_PERMISSIONS.items():
            if role in allowed_roles:
                allowed_operations.append(operation)

        return allowed_operations

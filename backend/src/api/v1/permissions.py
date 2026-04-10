"""
Permissions API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional

from backend.src.services.permissions import PermissionService

router = APIRouter(prefix="/api/v1", tags=["Permissions"])


class AssignRoleRequest(BaseModel):
    role: str = Field(..., description="Role to assign (owner, admin, editor, viewer, guest)")


class CheckPermissionRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID")
    operation: str = Field(..., description="Operation to check")


@router.get("/users/{user_id}/permissions")
async def get_user_permissions(
    user_id: str,
    family_tree_id: Optional[str] = None,
):
    """
    Get all permissions for a user.

    Args:
        user_id: User ID
        family_tree_id: Optional family tree ID to get permissions for specific tree

    Returns:
        dict: User permissions
    """
    # TODO: Implement with authentication
    # current_user_id = get_current_user_id()

    # Users can only view their own permissions
    # if current_user_id != user_id and not is_admin(current_user_id):
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="You can only view your own permissions"
    #     )

    if family_tree_id:
        # Get permissions for specific family tree
        permissions = PermissionService.get_user_permissions(
            db=get_db_session(),
            user_id=user_id,
            family_tree_id=family_tree_id,
        )

        role = PermissionService.get_user_role(
            db=get_db_session(),
            user_id=user_id,
            family_tree_id=family_tree_id,
        )

        return {
            "user_id": user_id,
            "family_tree_id": family_tree_id,
            "role": role.value if role else None,
            "permissions": permissions,
        }
    else:
        # Get all family trees user has access to
        family_tree_roles = PermissionService.get_user_family_trees(
            db=get_db_session(),
            user_id=user_id,
        )

        return {
            "user_id": user_id,
            "family_trees": [
                {
                    "family_tree_id": str(role.family_tree_id),
                    "role": role.role.value,
                    "permissions": PermissionService.get_user_permissions(
                        db=get_db_session(),
                        user_id=user_id,
                        family_tree_id=str(role.family_tree_id),
                    ),
                }
                for role in family_tree_roles
            ],
        }


@router.post("/permissions/check")
async def check_permission(request: CheckPermissionRequest):
    """
    Check if user has permission for an operation.

    Args:
        request: Permission check request

    Returns:
        dict: Permission check result
    """
    # TODO: Implement with authentication
    # user_id = get_current_user_id()
    user_id = "user-id-placeholder"

    has_permission = PermissionService.check_permission(
        db=get_db_session(),
        user_id=user_id,
        family_tree_id=request.family_tree_id,
        operation=request.operation,
    )

    return {
        "user_id": user_id,
        "family_tree_id": request.family_tree_id,
        "operation": request.operation,
        "has_permission": has_permission,
    }


@router.post("/family-trees/{family_tree_id}/members/{user_id}/role")
async def assign_user_role(
    family_tree_id: str,
    user_id: str,
    request: AssignRoleRequest,
):
    """
    Assign or update user's role for a family tree.

    Args:
        family_tree_id: Family tree ID
        user_id: User ID to assign role to
        request: Role assignment request

    Returns:
        dict: Updated user role
    """
    # TODO: Implement with authentication and permission check
    # admin_user_id = get_current_user_id()

    # Verify admin has permission to manage permissions
    has_permission = PermissionService.check_permission(
        db=get_db_session(),
        user_id=admin_user_id,
        family_tree_id=family_tree_id,
        operation="manage_permissions",
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to manage roles for this family tree"
        )

    # Convert role string to enum
    from backend.src.models.user_family_tree_role import UserRole

    try:
        role = UserRole(request.role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role: {request.role}"
        )

    # Assign role
    user_role = PermissionService.assign_role(
        db=get_db_session(),
        family_tree_id=family_tree_id,
        user_id=user_id,
        role=role,
        assigned_by=admin_user_id,
    )

    return {
        "id": str(user_role.id),
        "user_id": str(user_role.user_id),
        "family_tree_id": str(user_role.family_tree_id),
        "role": user_role.role.value,
        "assigned_by": str(user_role.assigned_by) if user_role.assigned_by else None,
        "assigned_at": user_role.assigned_at.isoformat(),
    }


@router.delete("/family-trees/{family_tree_id}/members/{user_id}/role")
async def revoke_user_role(
    family_tree_id: str,
    user_id: str,
):
    """
    Revoke user's role for a family tree.

    Args:
        family_tree_id: Family tree ID
        user_id: User ID to revoke role from

    Returns:
        dict: Success message
    """
    # TODO: Implement with authentication and permission check
    # admin_user_id = get_current_user_id()

    # Verify admin has permission to manage permissions
    has_permission = PermissionService.check_permission(
        db=get_db_session(),
        user_id=admin_user_id,
        family_tree_id=family_tree_id,
        operation="manage_permissions",
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to revoke roles for this family tree"
        )

    # Revoke role
    PermissionService.revoke_role(
        db=get_db_session(),
        family_tree_id=family_tree_id,
        user_id=user_id,
    )

    return {"message": "Role revoked successfully"}


@router.get("/family-trees/{family_tree_id}/members")
async def get_family_tree_members(
    family_tree_id: str,
    skip: int = 0,
    limit: int = 20,
):
    """
    Get all members of a family tree with their roles.

    Args:
        family_tree_id: Family tree ID
        skip: Pagination skip
        limit: Pagination limit

    Returns:
        List[dict]: List of family tree members with roles
    """
    # TODO: Implement with authentication and permission check
    # user_id = get_current_user_id()

    # Verify user has permission to view family tree members
    has_permission = PermissionService.check_permission(
        db=get_db_session(),
        user_id=user_id,
        family_tree_id=family_tree_id,
        operation="view_permissions",
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view family tree members"
        )

    # Get family tree members
    members = PermissionService.get_family_tree_members(
        db=get_db_session(),
        family_tree_id=family_tree_id,
        skip=skip,
        limit=limit,
    )

    return [
        {
            "id": str(member.id),
            "user_id": str(member.user_id),
            "family_tree_id": str(member.family_tree_id),
            "role": member.role.value,
            "assigned_by": str(member.assigned_by) if member.assigned_by else None,
            "assigned_at": member.assigned_at.isoformat(),
            "can_edit": member.can_edit,
            "can_delete": member.can_delete,
            "can_manage_permissions": member.can_manage_permissions,
            "can_approve_join_requests": member.can_approve_join_requests,
            "can_export": member.can_export,
        }
        for member in members
    ]


# Helper function (TODO: implement)
def get_db_session():
    """Get database session"""
    # TODO: Implement proper database session management
    from backend.src.db.connection import get_db_session as _get_db_session
    return _get_db_session()

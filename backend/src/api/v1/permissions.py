"""
Permissions API endpoints
"""

from fastapi import APIRouter, HTTPException, status, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional

from src.services.permissions import PermissionService
from src.models.user_family_tree_role import UserFamilyTreeRole, UserRole
from src.models.user import User
from src.api.middleware.auth import get_current_user
from src.db.connection import get_db_session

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
    current_user: User = Depends(get_current_user),
):
    """
    Get all permissions for a user.

    Args:
        user_id: User ID
        family_tree_id: Optional family tree ID to get permissions for specific tree

    Returns:
        dict: User permissions
    """
    if str(current_user.id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own permissions"
        )

    try:
        with get_db_session() as db:
            if family_tree_id:
                role = PermissionService.get_user_role(
                    db=db,
                    user_id=user_id,
                    family_tree_id=family_tree_id,
                )

                permissions = PermissionService.get_user_permissions(
                    db=db,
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
                family_tree_roles = PermissionService.get_user_family_trees(
                    db=db,
                    user_id=user_id,
                )

                return {
                    "user_id": user_id,
                    "family_trees": [
                        {
                            "family_tree_id": str(role.family_tree_id),
                            "role": role.role.value,
                            "permissions": PermissionService.get_user_permissions(
                                db=db,
                                user_id=user_id,
                                family_tree_id=str(role.family_tree_id),
                            ),
                        }
                        for role in family_tree_roles
                    ],
                }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch user permissions: {str(e)}"
        )


@router.post("/permissions/check")
async def check_permission_endpoint(
    request: CheckPermissionRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Check if user has permission for an operation.

    Args:
        request: Permission check request

    Returns:
        dict: Permission check result
    """
    try:
        with get_db_session() as db:
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=request.family_tree_id,
                operation=request.operation,
            )

            return {
                "user_id": str(current_user.id),
                "family_tree_id": request.family_tree_id,
                "operation": request.operation,
                "has_permission": has_permission,
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check permission: {str(e)}"
        )


@router.post("/family-trees/{family_tree_id}/members/{user_id}/role")
async def assign_user_role(
    family_tree_id: str,
    user_id: str,
    request: AssignRoleRequest,
    current_user: User = Depends(get_current_user),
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
    try:
        with get_db_session() as db:
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=family_tree_id,
                operation="manage_permissions",
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to manage roles for this family tree"
                )

            try:
                role = UserRole(request.role.lower())
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid role: {request.role}"
                )

            user_role = PermissionService.assign_role(
                db=db,
                family_tree_id=family_tree_id,
                user_id=user_id,
                role=role,
                assigned_by=str(current_user.id),
            )

            return {
                "id": str(user_role.id),
                "user_id": str(user_role.user_id),
                "family_tree_id": str(user_role.family_tree_id),
                "role": user_role.role.value,
                "assigned_by": str(user_role.assigned_by) if user_role.assigned_by else None,
                "assigned_at": user_role.assigned_at.isoformat() if user_role.assigned_at else None,
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign role: {str(e)}"
        )


@router.delete("/family-trees/{family_tree_id}/members/{user_id}/role")
async def revoke_user_role(
    family_tree_id: str,
    user_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Revoke user's role for a family tree.

    Args:
        family_tree_id: Family tree ID
        user_id: User ID to revoke role from

    Returns:
        dict: Success message
    """
    try:
        with get_db_session() as db:
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=family_tree_id,
                operation="manage_permissions",
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to revoke roles for this family tree"
                )

            PermissionService.revoke_role(
                db=db,
                family_tree_id=family_tree_id,
                user_id=user_id,
            )

            return {
                "message": "Role revoked successfully",
                "user_id": user_id,
                "family_tree_id": family_tree_id,
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to revoke role: {str(e)}"
        )


@router.get("/family-trees/{family_tree_id}/members")
async def get_family_tree_members(
    family_tree_id: str,
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = Query(20, ge=1, le=100, description="Pagination limit"),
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
    try:
        with get_db_session() as db:
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=family_tree_id,
                operation="view_permissions",
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to view family tree members"
                )

            members = PermissionService.get_family_tree_members(
                db=db,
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
                    "assigned_at": member.assigned_at.isoformat() if member.assigned_at else None,
                    "can_edit": member.can_edit,
                    "can_delete": member.can_delete,
                    "can_manage_permissions": member.can_manage_permissions,
                    "can_approve_join_requests": member.can_approve_join_requests,
                    "can_export": member.can_export,
                }
                for member in members
            ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch family tree members: {str(e)}"
        )

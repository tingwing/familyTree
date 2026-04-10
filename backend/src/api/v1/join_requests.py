"""
Join request API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from sqlalchemy.orm import Session

from backend.src.services.join_request import JoinRequestService
from backend.src.services.permissions import PermissionService
from backend.src.models.user_family_tree_role import UserRole

router = APIRouter(prefix="/api/v1", tags=["Join Requests"])


class CreateJoinRequestRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID to join")
    relationship_info: str = Field(..., min_length=1, max_length=500, description="Relationship to family tree")
    message: Optional[str] = Field(None, max_length=1000, description="Optional message")


class ApproveJoinRequestRequest(BaseModel):
    role: str = Field(default="viewer", description="Role to assign to user")


class RejectJoinRequestRequest(BaseModel):
    rejection_reason: Optional[str] = Field(None, max_length=500, description="Reason for rejection")


@router.post("/family-trees/{family_tree_id}/join-requests")
async def create_join_request(request: CreateJoinRequestRequest):
    """
    Create a new join request for a family tree.

    Args:
        family_tree_id: Family tree ID
        request: Join request data

    Returns:
        dict: Created join request
    """
    # TODO: Implement with authentication
    # user_id = get_current_user_id()
    user_id = "user-id-placeholder"

    try:
        join_request = await JoinRequestService.create_join_request(
            db=get_db_session(),
            family_tree_id=request.family_tree_id,
            user_id=user_id,
            relationship_info=request.relationship_info,
            message=request.message,
        )

        # TODO: Notify admins about new join request
        # await NotificationService.notify_new_join_request(
        #     db=get_db_session(),
        #     admin_ids=get_family_tree_admins(request.family_tree_id),
        #     family_tree_name=get_family_tree_name(request.family_tree_id),
        #     requester_name=get_user_name(user_id),
        #     relationship_info=request.relationship_info,
        # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_info,
            "message": join_request.message,
            "status": join_request.status.value,
            "created_at": join_request.created_at.isoformat(),
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/join-requests")
async def get_join_requests(
    family_tree_id: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
):
    """
    Get join requests. Admins can see all requests for family trees they manage.

    Args:
        family_tree_id: Optional family tree ID filter
        status: Optional status filter
        skip: Pagination skip
        limit: Pagination limit

    Returns:
        List[dict]: List of join requests
    """
    # TODO: Implement with authentication and permission check
    # user_id = get_current_user_id()
    user_id = "user-id-placeholder"

    # If family_tree_id provided, verify user has permission to view join requests
    if family_tree_id:
        has_permission = PermissionService.check_permission(
            db=get_db_session(),
            user_id=user_id,
            family_tree_id=family_tree_id,
            operation="manage_join_requests",
        )
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to view join requests for this family tree"
            )

    # Get join requests
    if family_tree_id:
        join_requests = await JoinRequestService.get_join_requests_for_family_tree(
            db=get_db_session(),
            family_tree_id=family_tree_id,
            status=status,
            skip=skip,
            limit=limit,
        )
    else:
        # Get user's own join requests
        join_requests = await JoinRequestService.get_user_join_requests(
            db=get_db_session(),
            user_id=user_id,
            status=status,
            skip=skip,
            limit=limit,
        )

    return [
        {
            "id": str(req.id),
            "family_tree_id": str(req.family_tree_id),
            "user_id": str(req.user_id),
            "relationship_info": req.relationship_info,
            "message": req.message,
            "status": req.status.value,
            "approved_by": str(req.approved_by) if req.approved_by else None,
            "approved_at": req.approved_at.isoformat() if req.approved_at else None,
            "rejection_reason": req.rejection_reason,
            "created_at": req.created_at.isoformat(),
        }
        for req in join_requests
    ]


@router.get("/join-requests/{request_id}")
async def get_join_request(request_id: str):
    """
    Get a specific join request.

    Args:
        request_id: Join request ID

    Returns:
        dict: Join request details
    """
    # TODO: Implement with authentication and permission check
    # user_id = get_current_user_id()
    user_id = "user-id-placeholder"

    join_request = await JoinRequestService.get_join_request(
        db=get_db_session(),
        request_id=request_id,
    )

    if not join_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Join request not found"
        )

    # Verify user has permission to view this request
    if join_request.user_id != user_id:
        has_permission = PermissionService.check_permission(
            db=get_db_session(),
            user_id=user_id,
            family_tree_id=join_request.family_tree_id,
            operation="manage_join_requests",
        )
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to view this join request"
            )

    return {
        "id": str(join_request.id),
        "family_tree_id": str(join_request.family_tree_id),
        "user_id": str(join_request.user_id),
        "relationship_info": join_request.relationship_info,
        "message": join_request.message,
        "status": join_request.status.value,
        "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
        "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
        "rejection_reason": join_request.rejection_reason,
        "created_at": join_request.created_at.isoformat(),
    }


@router.put("/join-requests/{request_id}/approve")
async def approve_join_request(
    request_id: str,
    request: ApproveJoinRequestRequest,
):
    """
    Approve a join request.

    Args:
        request_id: Join request ID
        request: Approval request data

    Returns:
        dict: Updated join request
    """
    # TODO: Implement with authentication and permission check
    # user_id = get_current_user_id()
    admin_user_id = "admin-user-id-placeholder"

    try:
        # Get join request to get family_tree_id
        join_request = await JoinRequestService.get_join_request(
            db=get_db_session(),
            request_id=request_id,
        )

        if not join_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Join request not found"
            )

        # Verify admin has permission
        has_permission = PermissionService.check_permission(
            db=get_db_session(),
            user_id=admin_user_id,
            family_tree_id=join_request.family_tree_id,
            operation="manage_join_requests",
        )
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to approve join requests"
            )

        # Convert role string to enum
        try:
            role = UserRole(request.role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {request.role}"
            )

        # Approve join request
        join_request = await JoinRequestService.approve_join_request(
            db=get_db_session(),
            request_id=request_id,
            admin_user_id=admin_user_id,
            role=role,
        )

        # TODO: Notify user about approval
        # await NotificationService.notify_join_request_approved(
        #     db=get_db_session(),
        #     user_id=join_request.user_id,
        #     family_tree_name=get_family_tree_name(join_request.family_tree_id),
        #     role=request.role,
        # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_info,
            "message": join_request.message,
            "status": join_request.status.value,
            "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
            "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/join-requests/{request_id}/reject")
async def reject_join_request(
    request_id: str,
    request: RejectJoinRequestRequest,
):
    """
    Reject a join request.

    Args:
        request_id: Join request ID
        request: Rejection request data

    Returns:
        dict: Updated join request
    """
    # TODO: Implement with authentication and permission check
    # user_id = get_current_user_id()
    admin_user_id = "admin-user-id-placeholder"

    try:
        # Get join request to get family_tree_id
        join_request = await JoinRequestService.get_join_request(
            db=get_db_session(),
            request_id=request_id,
        )

        if not join_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Join request not found"
            )

        # Verify admin has permission
        has_permission = PermissionService.check_permission(
            db=get_db_session(),
            user_id=admin_user_id,
            family_tree_id=join_request.family_tree_id,
            operation="manage_join_requests",
        )
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to reject join requests"
            )

        # Reject join request
        join_request = await JoinRequestService.reject_join_request(
            db=get_db_session(),
            request_id=request_id,
            admin_user_id=admin_user_id,
            rejection_reason=request.rejection_reason,
        )

        # TODO: Notify user about rejection
        # await NotificationService.notify_join_request_rejected(
        #     db=get_db_session(),
        #     user_id=join_request.user_id,
        #     family_tree_name=get_family_tree_name(join_request.family_tree_id),
        #     rejection_reason=request.rejection_reason,
        # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_info,
            "message": join_request.message,
            "status": join_request.status.value,
            "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
            "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
            "rejection_reason": join_request.rejection_reason,
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/join-requests/{request_id}")
async def cancel_join_request(request_id: str):
    """
    Cancel a pending join request.

    Args:
        request_id: Join request ID

    Returns:
        dict: Updated join request
    """
    # TODO: Implement with authentication
    # user_id = get_current_user_id()
    user_id = "user-id-placeholder"

    try:
        join_request = await JoinRequestService.cancel_join_request(
            db=get_db_session(),
            request_id=request_id,
            user_id=user_id,
        )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "status": join_request.status.value,
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# Helper function (TODO: implement)
def get_db_session() -> Session:
    """Get database session"""
    # TODO: Implement proper database session management
    from backend.src.db.connection import get_db_session as _get_db_session
    return _get_db_session()

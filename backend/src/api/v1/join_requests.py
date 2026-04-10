"""
Join request API endpoints
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from typing import Optional, List

from backend.src.models.join_request import JoinRequest, JoinRequestStatus
from backend.src.models.family_tree import FamilyTree
from backend.src.models.user import User
from backend.src.models.user_family_tree_role import UserFamilyTreeRole, UserRole
from backend.src.api.middleware.auth import get_current_user, check_permission
from backend.src.services.join_request import JoinRequestService
from backend.src.services.permissions import PermissionService
from backend.src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1", tags=["Join Requests"])


class CreateJoinRequestRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID to join")
    relationship_info: str = Field(..., min_length=1, max_length=500, description="Relationship to family tree")
    message: Optional[str] = Field(None, max_length=1000, description="Optional message")


class ApproveJoinRequestRequest(BaseModel):
    role: str = Field("viewer", description="Role to assign to user")


class RejectJoinRequestRequest(BaseModel):
    rejection_reason: Optional[str] = Field(None, max_length=500, description="Reason for rejection")


@router.post("/family-trees/{family_tree_id}/join-requests")
async def create_join_request(family_tree_id: str, request: CreateJoinRequestRequest):
    """
    Create a new join request for a family tree.

    Args:
        family_tree_id: Family tree ID
        request: Join request data

    Returns:
        dict: Created join request
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Check if tree allows join requests
            if not tree.can_join_via_request():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This family tree does not accept join requests"
                )

            # Check if user is already a member
            existing_role = db.query(UserFamilyTreeRole).filter_by(
                user_id=current_user.id,
                family_tree_id=family_tree_id
            ).first()

            if existing_role:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You are already a member of this family tree"
                )

            # Create join request
            join_request = JoinRequest(
                family_tree_id=family_tree_id,
                user_id=current_user.id,
                relationship_description=request.relationship_info,
                message=request.message,
                status=JoinRequestStatus.PENDING,
            )

            db.add(join_request)
            db.commit()
            db.refresh(join_request)

            # TODO: Notify admins about new join request
            # await NotificationService.notify_new_join_request(
            #     admin_ids=get_family_tree_admins(family_tree_id),
            #     family_tree_name=tree.name,
            #     requester_name=getattr(current_user, 'username', 'user'),
            #     relationship_info=request.relationship_info,
            # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_description,
            "message": join_request.message,
            "status": join_request.status.value,
            "created_at": join_request.created_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create join request: {str(e)}"
        )


@router.get("/join-requests")
async def get_join_requests(
    family_tree_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = Field(20, ge=1, le=100, description="Pagination limit"),
):
    """
    Get join requests. Admins can see all requests for family trees they manage.

    Args:
        family_tree_id: Optional family tree ID filter
        status_filter: Optional status filter
        skip: Pagination skip
        limit: Pagination limit

    Returns:
        List[dict]: List of join requests
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            # If family_tree_id provided, verify user has permission to view join requests
            if family_tree_id:
                has_permission = PermissionService.check_permission(
                    db=db,
                    user_id=str(current_user.id),
                    family_tree_id=family_tree_id,
                    operation="manage_join_requests",
                )
                if not has_permission:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You don't have permission to view join requests for this family tree"
                    )

            # Parse status filter
            status_enum = None
            if status_filter:
                try:
                    status_enum = JoinRequestStatus(status_filter.lower())
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid status: {status_filter}"
                    )

            # Get join requests
            if family_tree_id:
                join_requests = db.query(JoinRequest).filter_by(
                    family_tree_id=family_tree_id,
                    deleted_at=None
                )

                if status_enum:
                    join_requests = join_requests.filter_by(status=status_enum)

                join_requests = join_requests.order_by(JoinRequest.created_at.desc()).offset(skip).limit(limit).all()
            else:
                # Get user's own join requests
                join_requests = db.query(JoinRequest).filter_by(
                    user_id=current_user.id,
                    deleted_at=None
                )

                if status_enum:
                    join_requests = join_requests.filter_by(status=status_enum)

                join_requests = join_requests.order_by(JoinRequest.created_at.desc()).offset(skip).limit(limit).all()

            return [
                {
                    "id": str(req.id),
                    "family_tree_id": str(req.family_tree_id),
                    "user_id": str(req.user_id),
                    "relationship_info": req.relationship_description,
                    "message": req.message,
                    "status": req.status.value,
                    "approved_by": str(req.approved_by) if req.approved_by else None,
                    "approved_at": req.approved_at.isoformat() if req.approved_at else None,
                    "rejection_reason": req.rejection_reason,
                    "created_at": req.created_at.isoformat(),
                    "updated_at": req.updated_at.isoformat(),
                }
                for req in join_requests
            ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch join requests: {str(e)}"
        )


@router.get("/join-requests/{request_id}")
async def get_join_request(request_id: str):
    """
    Get a specific join request.

    Args:
        request_id: Join request ID

    Returns:
        dict: Join request details
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            join_request = db.query(JoinRequest).filter_by(id=request_id, deleted_at=None).first()

            if not join_request:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Join request not found"
                )

            # Verify user has permission to view this request
            if str(join_request.user_id) != str(current_user.id):
                has_permission = PermissionService.check_permission(
                    db=db,
                    user_id=str(current_user.id),
                    family_tree_id=str(join_request.family_tree_id),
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
                "relationship_info": join_request.relationship_description,
                "message": join_request.message,
                "status": join_request.status.value,
                "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
                "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
                "rejection_reason": join_request.rejection_reason,
                "created_at": join_request.created_at.isoformat(),
                "updated_at": join_request.updated_at.isoformat(),
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch join request: {str(e)}"
        )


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
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Get join request to get family_tree_id
            join_request = db.query(JoinRequest).filter_by(id=request_id, deleted_at=None).first()

            if not join_request:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Join request not found"
                )

            # Verify admin has permission
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=str(join_request.family_tree_id),
                operation="manage_join_requests",
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to approve join requests"
                )

            # Convert role string to enum
            try:
                role = UserRole(request.role.lower())
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid role: {request.role}"
                )

            # Approve join request
            join_request.status = JoinRequestStatus.APPROVED
            join_request.approved_by = current_user.id
            join_request.approved_at = datetime.now()

            # Create user family tree role
            user_role = UserFamilyTreeRole(
                user_id=join_request.user_id,
                family_tree_id=join_request.family_tree_id,
                role=role,
                assigned_by=current_user.id,
                assigned_at=datetime.now(),
            )

            db.add(user_role)
            db.commit()
            db.refresh(join_request)

            # TODO: Notify user about approval
            # await NotificationService.notify_join_request_approved(
            #     user_id=join_request.user_id,
            #     family_tree_name=get_family_tree_name(join_request.family_tree_id),
            #     role=request.role,
            # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_description,
            "message": join_request.message,
            "status": join_request.status.value,
            "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
            "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
            "assigned_role": role.value,
            "updated_at": join_request.updated_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve join request: {str(e)}"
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
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Get join request to get family_tree_id
            join_request = db.query(JoinRequest).filter_by(id=request_id, deleted_at=None).first()

            if not join_request:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Join request not found"
                )

            # Verify admin has permission
            has_permission = PermissionService.check_permission(
                db=db,
                user_id=str(current_user.id),
                family_tree_id=str(join_request.family_tree_id),
                operation="manage_join_requests",
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to reject join requests"
                )

            # Reject join request
            join_request.status = JoinRequestStatus.REJECTED
            join_request.approved_by = current_user.id
            join_request.approved_at = datetime.now()
            join_request.rejection_reason = request.rejection_reason

            db.commit()
            db.refresh(join_request)

            # TODO: Notify user about rejection
            # await NotificationService.notify_join_request_rejected(
            #     user_id=join_request.user_id,
            #     family_tree_name=get_family_tree_name(join_request.family_tree_id),
            #     rejection_reason=request.rejection_reason,
            # )

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "relationship_info": join_request.relationship_description,
            "message": join_request.message,
            "status": join_request.status.value,
            "approved_by": str(join_request.approved_by) if join_request.approved_by else None,
            "approved_at": join_request.approved_at.isoformat() if join_request.approved_at else None,
            "rejection_reason": join_request.rejection_reason,
            "updated_at": join_request.updated_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject join request: {str(e)}"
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
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            join_request = db.query(JoinRequest).filter_by(id=request_id, deleted_at=None).first()

            if not join_request:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Join request not found"
                )

            # Only owner can cancel
            if str(join_request.user_id) != str(current_user.id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can only cancel your own join requests"
                )

            if join_request.status != JoinRequestStatus.PENDING:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot cancel {join_request.status.value} join request"
                )

            # Cancel join request
            join_request.status = JoinRequestStatus.CANCELLED
            db.commit()

        return {
            "id": str(join_request.id),
            "family_tree_id": str(join_request.family_tree_id),
            "user_id": str(join_request.user_id),
            "status": join_request.status.value,
            "message": "Join request cancelled successfully",
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel join request: {str(e)}"
        )

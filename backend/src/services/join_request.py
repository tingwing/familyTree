"""
Join request service for managing family tree join requests
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from backend.src.models.join_request import JoinRequest, JoinRequestStatus
from backend.src.models.user_family_tree_role import UserFamilyTreeRole, UserRole


class JoinRequestService:
    """Service for managing family tree join requests"""

    @staticmethod
    async def create_join_request(
        db: Session,
        family_tree_id: str,
        user_id: str,
        relationship_info: str,
        message: Optional[str] = None,
    ) -> JoinRequest:
        """
        Create a new join request for a family tree.

        Args:
            db: Database session
            family_tree_id: Family tree ID to join
            user_id: User ID requesting to join
            relationship_info: Information about relationship to family tree
            message: Optional message from user

        Returns:
            JoinRequest: Created join request
        """
        # Check if user already has a pending request
        existing_request = (
            db.query(JoinRequest)
            .filter_by(
                family_tree_id=family_tree_id,
                user_id=user_id,
                status=JoinRequestStatus.PENDING,
            )
            .first()
        )

        if existing_request:
            raise ValueError("You already have a pending request for this family tree")

        # Create new join request
        join_request = JoinRequest(
            family_tree_id=family_tree_id,
            user_id=user_id,
            relationship_info=relationship_info,
            message=message,
            status=JoinRequestStatus.PENDING,
        )

        db.add(join_request)
        db.commit()
        db.refresh(join_request)

        return join_request

    @staticmethod
    async def get_join_requests_for_family_tree(
        db: Session,
        family_tree_id: str,
        status: Optional[JoinRequestStatus] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[JoinRequest]:
        """
        Get all join requests for a family tree.

        Args:
            db: Database session
            family_tree_id: Family tree ID
            status: Optional status filter
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[JoinRequest]: List of join requests
        """
        query = db.query(JoinRequest).filter_by(family_tree_id=family_tree_id)

        if status:
            query = query.filter_by(status=status)

        return query.order_by(JoinRequest.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    async def get_user_join_requests(
        db: Session,
        user_id: str,
        status: Optional[JoinRequestStatus] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[JoinRequest]:
        """
        Get all join requests for a user.

        Args:
            db: Database session
            user_id: User ID
            status: Optional status filter
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[JoinRequest]: List of join requests
        """
        query = db.query(JoinRequest).filter_by(user_id=user_id)

        if status:
            query = query.filter_by(status=status)

        return query.order_by(JoinRequest.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    async def get_join_request(
        db: Session,
        request_id: str,
    ) -> Optional[JoinRequest]:
        """
        Get a specific join request.

        Args:
            db: Database session
            request_id: Join request ID

        Returns:
            Optional[JoinRequest]: Join request or None
        """
        return db.query(JoinRequest).filter_by(id=request_id).first()

    @staticmethod
    async def approve_join_request(
        db: Session,
        request_id: str,
        admin_user_id: str,
        role: UserRole = UserRole.VIEWER,
    ) -> JoinRequest:
        """
        Approve a join request and assign role to user.

        Args:
            db: Database session
            request_id: Join request ID
            admin_user_id: Admin user ID approving the request
            role: Role to assign to the user

        Returns:
            JoinRequest: Updated join request
        """
        join_request = (
            db.query(JoinRequest).filter_by(id=request_id).first()
        )

        if not join_request:
            raise ValueError("Join request not found")

        if join_request.status != JoinRequestStatus.PENDING:
            raise ValueError(f"Join request is already {join_request.status.value}")

        # Update join request status
        join_request.status = JoinRequestStatus.APPROVED
        join_request.approved_by = admin_user_id
        join_request.approved_at = datetime.utcnow()

        # Create user family tree role
        user_role = UserFamilyTreeRole(
            user_id=join_request.user_id,
            family_tree_id=join_request.family_tree_id,
            role=role,
            assigned_by=admin_user_id,
            assigned_at=datetime.utcnow(),
        )

        db.add(user_role)
        db.commit()
        db.refresh(join_request)

        return join_request

    @staticmethod
    async def reject_join_request(
        db: Session,
        request_id: str,
        admin_user_id: str,
        rejection_reason: Optional[str] = None,
    ) -> JoinRequest:
        """
        Reject a join request.

        Args:
            db: Database session
            request_id: Join request ID
            admin_user_id: Admin user ID rejecting the request
            rejection_reason: Optional reason for rejection

        Returns:
            JoinRequest: Updated join request
        """
        join_request = (
            db.query(JoinRequest).filter_by(id=request_id).first()
        )

        if not join_request:
            raise ValueError("Join request not found")

        if join_request.status != JoinRequestStatus.PENDING:
            raise ValueError(f"Join request is already {join_request.status.value}")

        # Update join request status
        join_request.status = JoinRequestStatus.REJECTED
        join_request.approved_by = admin_user_id
        join_request.approved_at = datetime.utcnow()
        join_request.rejection_reason = rejection_reason

        db.commit()
        db.refresh(join_request)

        return join_request

    @staticmethod
    async def cancel_join_request(
        db: Session,
        request_id: str,
        user_id: str,
    ) -> JoinRequest:
        """
        Cancel a pending join request.

        Args:
            db: Database session
            request_id: Join request ID
            user_id: User ID requesting cancellation

        Returns:
            JoinRequest: Updated join request
        """
        join_request = (
            db.query(JoinRequest).filter_by(id=request_id).first()
        )

        if not join_request:
            raise ValueError("Join request not found")

        if join_request.user_id != user_id:
            raise ValueError("You can only cancel your own join requests")

        if join_request.status != JoinRequestStatus.PENDING:
            raise ValueError(f"Cannot cancel {join_request.status.value} join request")

        # Update join request status
        join_request.status = JoinRequestStatus.CANCELLED

        db.commit()
        db.refresh(join_request)

        return join_request

    @staticmethod
    async def get_pending_count(
        db: Session,
        family_tree_id: str,
    ) -> int:
        """
        Get count of pending join requests for a family tree.

        Args:
            db: Database session
            family_tree_id: Family tree ID

        Returns:
            int: Count of pending requests
        """
        return (
            db.query(JoinRequest)
            .filter_by(
                family_tree_id=family_tree_id,
                status=JoinRequestStatus.PENDING,
            )
            .count()
        )

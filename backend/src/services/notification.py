"""
Notification service for managing in-app notifications
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from backend.src.models.notification import Notification, NotificationType, NotificationStatus


class NotificationService:
    """Service for managing in-app notifications"""

    @staticmethod
    async def create_notification(
        db: Session,
        user_id: str,
        notification_type: NotificationType,
        title: str,
        message: str,
        related_id: Optional[str] = None,
        related_type: Optional[str] = None,
    ) -> Notification:
        """
        Create a new notification for a user.

        Args:
            db: Database session
            user_id: User ID to notify
            notification_type: Type of notification
            title: Notification title
            message: Notification message
            related_id: Optional related entity ID
            related_type: Optional related entity type

        Returns:
            Notification: Created notification
        """
        notification = Notification(
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            related_id=related_id,
            related_type=related_type,
            status=NotificationStatus.UNREAD,
        )

        db.add(notification)
        db.commit()
        db.refresh(notification)

        return notification

    @staticmethod
    async def get_user_notifications(
        db: Session,
        user_id: str,
        status: Optional[NotificationStatus] = None,
        notification_type: Optional[NotificationType] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[Notification]:
        """
        Get notifications for a user.

        Args:
            db: Database session
            user_id: User ID
            status: Optional status filter
            notification_type: Optional type filter
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[Notification]: List of notifications
        """
        query = db.query(Notification).filter_by(user_id=user_id)

        if status:
            query = query.filter_by(status=status)

        if notification_type:
            query = query.filter_by(notification_type=notification_type)

        return query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    async def get_notification(
        db: Session,
        notification_id: str,
    ) -> Optional[Notification]:
        """
        Get a specific notification.

        Args:
            db: Database session
            notification_id: Notification ID

        Returns:
            Optional[Notification]: Notification or None
        """
        return db.query(Notification).filter_by(id=notification_id).first()

    @staticmethod
    async def mark_as_read(
        db: Session,
        notification_id: str,
    ) -> Notification:
        """
        Mark a notification as read.

        Args:
            db: Database session
            notification_id: Notification ID

        Returns:
            Notification: Updated notification
        """
        notification = (
            db.query(Notification).filter_by(id=notification_id).first()
        )

        if not notification:
            raise ValueError("Notification not found")

        notification.status = NotificationStatus.READ
        notification.read_at = datetime.utcnow()

        db.commit()
        db.refresh(notification)

        return notification

    @staticmethod
    async def mark_all_as_read(
        db: Session,
        user_id: str,
    ) -> int:
        """
        Mark all notifications for a user as read.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            int: Number of notifications marked as read
        """
        notifications = (
            db.query(Notification)
            .filter_by(
                user_id=user_id,
                status=NotificationStatus.UNREAD,
            )
            .all()
        )

        for notification in notifications:
            notification.status = NotificationStatus.READ
            notification.read_at = datetime.utcnow()

        db.commit()

        return len(notifications)

    @staticmethod
    async def delete_notification(
        db: Session,
        notification_id: str,
    ) -> None:
        """
        Delete a notification.

        Args:
            db: Database session
            notification_id: Notification ID
        """
        notification = (
            db.query(Notification).filter_by(id=notification_id).first()
        )

        if not notification:
            raise ValueError("Notification not found")

        db.delete(notification)
        db.commit()

    @staticmethod
    async def get_unread_count(
        db: Session,
        user_id: str,
    ) -> int:
        """
        Get count of unread notifications for a user.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            int: Count of unread notifications
        """
        return (
            db.query(Notification)
            .filter_by(
                user_id=user_id,
                status=NotificationStatus.UNREAD,
            )
            .count()
        )

    @staticmethod
    async def notify_join_request_approved(
        db: Session,
        user_id: str,
        family_tree_name: str,
        role: str,
    ) -> Notification:
        """
        Notify user that their join request was approved.

        Args:
            db: Database session
            user_id: User ID to notify
            family_tree_name: Name of the family tree
            role: Assigned role

        Returns:
            Notification: Created notification
        """
        return await NotificationService.create_notification(
            db=db,
            user_id=user_id,
            notification_type=NotificationType.JOIN_REQUEST_APPROVED,
            title="加入申请已通过",
            message=f"您加入"{family_tree_name}"的申请已通过，您的角色是 {role}。",
        )

    @staticmethod
    async def notify_join_request_rejected(
        db: Session,
        user_id: str,
        family_tree_name: str,
        rejection_reason: Optional[str] = None,
    ) -> Notification:
        """
        Notify user that their join request was rejected.

        Args:
            db: Database session
            user_id: User ID to notify
            family_tree_name: Name of the family tree
            rejection_reason: Optional rejection reason

        Returns:
            Notification: Created notification
        """
        message = f"您加入"{family_tree_name}"的申请已被拒绝。"
        if rejection_reason:
            message += f"\n拒绝原因：{rejection_reason}"

        return await NotificationService.create_notification(
            db=db,
            user_id=user_id,
            notification_type=NotificationType.JOIN_REQUEST_REJECTED,
            title="加入申请已拒绝",
            message=message,
        )

    @staticmethod
    async def notify_new_join_request(
        db: Session,
        admin_ids: List[str],
        family_tree_name: str,
        requester_name: str,
        relationship_info: str,
    ) -> List[Notification]:
        """
        Notify admins about new join request.

        Args:
            db: Database session
            admin_ids: List of admin user IDs to notify
            family_tree_name: Name of the family tree
            requester_name: Name of the requester
            relationship_info: Information about relationship

        Returns:
            List[Notification]: Created notifications
        """
        notifications = []
        for admin_id in admin_ids:
            notification = await NotificationService.create_notification(
                db=db,
                user_id=admin_id,
                notification_type=NotificationType.JOIN_REQUEST_RECEIVED,
                title="新的加入申请",
                message=f"{requester_name} 请求加入"{family_tree_name}"\n关系信息：{relationship_info}",
            )
            notifications.append(notification)

        return notifications

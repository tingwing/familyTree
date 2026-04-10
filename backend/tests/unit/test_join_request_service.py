"""
Unit tests for Join Request Service
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from backend.src.services.join_request import JoinRequestService
from backend.src.models.join_request import JoinRequest, JoinRequestStatus


class TestJoinRequestService:
    """Test JoinRequestService operations."""

    @pytest.mark.asyncio
    async def test_create_join_request_success(self):
        """Test successful join request creation"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        request_data = {
            "message": "希望加入张氏族谱",
            "relationship": "侄子",
            "self_description": "我是张三的儿子张四的孙子",
        }

        with patch('backend.src.services.join_request.logger') as mock_logger:
            request = await JoinRequestService.create_join_request(
                family_tree_id, user_id, request_data
            )

            assert request is not None
            assert request.family_tree_id == family_tree_id
            assert request.user_id == user_id
            assert request.status == JoinRequestStatus.PENDING
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_join_request_validation_error(self):
        """Test creating join request with invalid data"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        invalid_data = {
            "message": "",  # Empty message
        }

        with pytest.raises(Exception):
            await JoinRequestService.create_join_request(
                family_tree_id, user_id, invalid_data
            )

    @pytest.mark.asyncio
    async def test_get_pending_requests(self):
        """Test retrieving pending join requests for a family tree"""
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            requests = await JoinRequestService.get_pending_requests(family_tree_id)

            assert all(req.status == JoinRequestStatus.PENDING for req in requests)
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_approve_join_request(self):
        """Test approving a join request"""
        request_id = "test-request-id"
        admin_user_id = "admin-user-id"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            result = await JoinRequestService.approve_join_request(
                request_id, admin_user_id
            )

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_reject_join_request(self):
        """Test rejecting a join request"""
        request_id = "test-request-id"
        admin_user_id = "admin-user-id"
        rejection_reason = "不符合族谱入族条件"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            result = await JoinRequestService.reject_join_request(
                request_id, admin_user_id, rejection_reason
            )

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_approve_with_role_assignment(self):
        """Test approving request with role assignment"""
        request_id = "test-request-id"
        admin_user_id = "admin-user-id"
        role = "editor"  # Based on relationship

        with patch('backend.src.services.join_request.logger') as mock_logger:
            result = await JoinRequestService.approve_join_request(
                request_id, admin_user_id, role=role
            )

            assert result is True

    @pytest.mark.asyncio
    async def test_get_user_join_requests(self):
        """Test retrieving all join requests for a user"""
        user_id = "test-user-id"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            requests = await JoinRequestService.get_user_join_requests(user_id)

            assert all(req.user_id == user_id for req in requests)
            mock_logger.debug.assert_called_once()


class TestJoinRequestServicePermissions:
    """Test permission checks in JoinRequestService."""

    @pytest.mark.asyncio
    async def test_approve_requires_admin_permission(self):
        """Test that only admin can approve requests"""
        request_id = "test-request-id"
        regular_user_id = "regular-user-id"

        with pytest.raises(Exception):
            await JoinRequestService.approve_join_request(
                request_id, regular_user_id
            )

    @pytest.mark.asyncio
    async def test_reject_requires_admin_permission(self):
        """Test that only admin can reject requests"""
        request_id = "test-request-id"
        regular_user_id = "regular-user-id"

        with pytest.raises(Exception):
            await JoinRequestService.reject_join_request(
                request_id, regular_user_id, "理由"
            )

    @pytest.mark.asyncio
    async def test_view_requests_permission(self):
        """Test permission for viewing pending requests"""
        family_tree_id = "test-tree-id"

        # Regular user should not see pending requests
        with pytest.raises(Exception):
            await JoinRequestService.get_pending_requests(
                family_tree_id, user_id="unauthorized-user"
            )


class TestJoinRequestServiceNotifications:
    """Test notification sending in JoinRequestService."""

    @pytest.mark.asyncio
    async def test_notify_on_approval(self):
        """Test that user is notified on approval"""
        request_id = "test-request-id"
        user_id = "test-user-id"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            with patch('backend.src.services.join_request.send_notification') as mock_notify:
                await JoinRequestService.approve_join_request(request_id, "admin-id")

                # Verify notification was sent
                mock_notify.assert_called_once_with(
                    user_id,
                    "您的加入请求已被批准",
                )

    @pytest.mark.asyncio
    async def test_notify_on_rejection(self):
        """Test that user is notified on rejection"""
        request_id = "test-request-id"
        user_id = "test-user-id"
        reason = "理由"

        with patch('backend.src.services.join_request.logger') as mock_logger:
            with patch('backend.src.services.join_request.send_notification') as mock_notify:
                await JoinRequestService.reject_join_request(
                    request_id, "admin-id", reason
                )

                # Verify notification was sent
                mock_notify.assert_called_once_with(
                    user_id,
                    f"您的加入请求已被拒绝：{reason}",
                )


class TestJoinRequestServiceValidation:
    """Test validation logic in JoinRequestService."""

    @pytest.mark.asyncio
    async def test_validate_request_message_length(self):
        """Test message length validation"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        # Too long message
        long_message = "希望" * 100

        with pytest.raises(Exception):
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"message": long_message}
            )

    @pytest.mark.asyncio
    async def test_validate_relationship_description(self):
        """Test relationship description validation"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with pytest.raises(Exception):
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"relationship": ""}
            )

    @pytest.mark.asyncio
    async def test_validate_self_description(self):
        """Test self description validation"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with pytest.raises(Exception):
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"self_description": ""}
            )


class TestJoinRequestServiceDuplicateRequests:
    """Test duplicate request handling."""

    @pytest.mark.asyncio
    async def test_prevent_duplicate_requests(self):
        """Test that duplicate requests are prevented"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        # First request
        with patch('backend.src.services.join_request.logger') as mock_logger:
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"message": "第一次请求"}
            )

        # Second request (should be rejected)
        with pytest.raises(Exception):
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"message": "重复请求"}
            )

    @pytest.mark.asyncio
    async def test_allow_request_after_rejection(self):
        """Test that new request is allowed after previous rejection"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        # First request and reject
        with patch('backend.src.services.join_request.logger') as mock_logger:
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"message": "第一次请求"}
            )

            # Assume it was rejected
            request_id = "test-request-id"
            await JoinRequestService.reject_join_request(
                request_id, "admin-id", "理由"
            )

        # Second request should be allowed
        with pytest.raises(Exception) == False:  # Should not raise
            await JoinRequestService.create_join_request(
                family_tree_id, user_id,
                {"message": "新请求"}
            )


class TestJoinRequestServiceLogging:
    """Test logging in JoinRequestService."""

    @pytest.mark.asyncio
    async def test_all_operations_logged(self):
        """Test that all operations are logged"""
        with patch('backend.src.services.join_request.logger') as mock_logger:
            # Create request
            await JoinRequestService.create_join_request(
                "tree-id", "user-id", {"message": "测试"}
            )

            # Get pending requests
            await JoinRequestService.get_pending_requests("tree-id")

            # Approve request
            await JoinRequestService.approve_join_request(
                "request-id", "admin-id"
            )

            # Reject request
            await JoinRequestService.reject_join_request(
                "request-id", "admin-id", "理由"
            )

            # Get user requests
            await JoinRequestService.get_user_join_requests("user-id")

            # Verify logging
            assert mock_logger.info.call_count >= 4
            assert mock_logger.debug.call_count >= 3

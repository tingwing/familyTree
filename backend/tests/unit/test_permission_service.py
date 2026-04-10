"""
Unit tests for Permission Service
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from backend.src.services.permissions import PermissionService
from backend.src.models.user_family_tree_role import UserFamilyTreeRole, UserRole


class TestPermissionService:
    """Test PermissionService operations."""

    @pytest.mark.asyncio
    async def test_get_user_permissions(self):
        """Test retrieving all permissions for a user"""
        user_id = "test-user-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            permissions = await PermissionService.get_user_permissions(user_id)

            assert permissions is not None
            assert isinstance(permissions, dict)
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_permissions_for_family_tree(self):
        """Test retrieving permissions for a specific family tree"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            permission = await PermissionService.get_user_permission_for_tree(
                user_id, family_tree_id
            )

            assert permission is not None
            assert permission.get("family_tree_id") == family_tree_id
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_check_read_permission(self):
        """Test read permission check"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"
        resource_type = "family_tree"

        # Owner should have read permission
        with patch('backend.src.services.permissions.logger') as mock_logger:
            has_permission = await PermissionService.check_permission(
                user_id, family_tree_id, "read", resource_type
            )

            assert has_permission is True

    @pytest.mark.asyncio
    async def test_check_write_permission_denied(self):
        """Test write permission check for non-owner"""
        user_id = "viewer-user-id"
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            has_permission = await PermissionService.check_permission(
                user_id, family_tree_id, "write", "member"
            )

            # Viewer should not have write permission
            assert has_permission is False

    @pytest.mark.asyncio
    async def test_assign_role_to_user(self):
        """Test assigning role to user for family tree"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"
        role = UserRole.EDITOR

        with patch('backend.src.services.permissions.logger') as mock_logger:
            result = await PermissionService.assign_role(
                user_id, family_tree_id, role
            )

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_remove_role_from_user(self):
        """Test removing role from user"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            result = await PermissionService.remove_role(user_id, family_tree_id)

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_role_hierarchy(self):
        """Test getting role hierarchy for inheritance"""
        expected_hierarchy = {
            UserRole.OWNER: ["write", "read", "admin", "delete", "invite"],
            UserRole.ADMIN: ["write", "read", "invite"],
            UserRole.EDITOR: ["write", "read"],
            UserRole.VIEWER: ["read"],
        }

        for role, permissions in expected_hierarchy.items():
            actual_permissions = PermissionService.get_role_permissions(role)
            assert set(actual_permissions) == set(permissions)


class TestPermissionServiceRoleHierarchy:
    """Test role hierarchy and inheritance."""

    @pytest.mark.asyncio
    async def test_owner_has_all_permissions(self):
        """Test that owner has all permissions"""
        user_id = "owner-user-id"
        family_tree_id = "test-tree-id"

        permissions = await PermissionService.get_user_permission_for_tree(
            user_id, family_tree_id
        )

        assert permissions.get("role") == UserRole.OWNER
        assert permissions.get("can_write") is True
        assert permissions.get("can_delete") is True
        assert permissions.get("can_invite") is True

    @pytest.mark.asyncio
    async def test_admin_has_limited_permissions(self):
        """Test that admin has limited permissions"""
        user_id = "admin-user-id"
        family_tree_id = "test-tree-id"

        permissions = await PermissionService.get_user_permission_for_tree(
            user_id, family_tree_id
        )

        assert permissions.get("role") == UserRole.ADMIN
        assert permissions.get("can_write") is True
        assert permissions.get("can_delete") is False
        assert permissions.get("can_invite") is True

    @pytest.mark.asyncio
    async def test_editor_has_write_permissions(self):
        """Test that editor has write permissions"""
        user_id = "editor-user-id"
        family_tree_id = "test-tree-id"

        permissions = await PermissionService.get_user_permission_for_tree(
            user_id, family_tree_id
        )

        assert permissions.get("role") == UserRole.EDITOR
        assert permissions.get("can_write") is True
        assert permissions.get("can_delete") is False
        assert permissions.get("can_invite") is False

    @pytest.mark.asyncio
    async def test_viewer_has_only_read_permissions(self):
        """Test that viewer has only read permissions"""
        user_id = "viewer-user-id"
        family_tree_id = "test-tree-id"

        permissions = await PermissionService.get_user_permission_for_tree(
            user_id, family_tree_id
        )

        assert permissions.get("role") == UserRole.VIEWER
        assert permissions.get("can_write") is False
        assert permissions.get("can_delete") is False
        assert permissions.get("can_invite") is False


class TestPermissionServiceValidation:
    """Test validation logic in PermissionService."""

    @pytest.mark.asyncio
    async def test_validate_role_value(self):
        """Test that only valid roles are accepted"""
        valid_roles = [
            UserRole.OWNER,
            UserRole.ADMIN,
            UserRole.EDITOR,
            UserRole.VIEWER,
        ]

        for role in valid_roles:
            result = await PermissionService.validate_role(role)
            assert result is True

    @pytest.mark.asyncio
    async def test_reject_invalid_role(self):
        """Test that invalid roles are rejected"""
        with pytest.raises(ValueError):
            await PermissionService.validate_role("invalid_role")

    @pytest.mark.asyncio
    async def test_prevent_role_escalation(self):
        """Test that regular users cannot assign owner role"""
        regular_user_id = "regular-user-id"
        target_user_id = "target-user-id"
        family_tree_id = "test-tree-id"

        # Regular user trying to assign owner role should fail
        with pytest.raises(Exception):
            await PermissionService.assign_role(
                target_user_id,
                family_tree_id,
                UserRole.OWNER,
                assigned_by=regular_user_id
            )

    @pytest.mark.asyncio
    async def test_admin_cannot_assign_admin_role(self):
        """Test that admin cannot assign admin role"""
        admin_user_id = "admin-user-id"
        target_user_id = "target-user-id"
        family_tree_id = "test-tree-id"

        with pytest.raises(Exception):
            await PermissionService.assign_role(
                target_user_id,
                family_tree_id,
                UserRole.ADMIN,
                assigned_by=admin_user_id
            )


class TestPermissionServiceCaching:
    """Test permission caching in PermissionService."""

    @pytest.mark.asyncio
    async def test_cache_user_permissions(self):
        """Test that user permissions are cached"""
        user_id = "test-user-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            # First call - should cache
            await PermissionService.get_user_permissions(user_id)

            # Second call - should use cache
            await PermissionService.get_user_permissions(user_id)

            # Cache should reduce database calls
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_invalidate_cache_on_role_change(self):
        """Test that cache is invalidated when role changes"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            # Get permissions (cached)
            await PermissionService.get_user_permission_for_tree(
                user_id, family_tree_id
            )

            # Change role (should invalidate cache)
            await PermissionService.assign_role(
                user_id, family_tree_id, UserRole.ADMIN
            )

            # Get permissions again (should fetch from database)
            await PermissionService.get_user_permission_for_tree(
                user_id, family_tree_id
            )

            # Cache should have been invalidated
            assert mock_logger.debug.call_count >= 2


class TestPermissionServiceErrorHandling:
    """Test error handling in PermissionService."""

    @pytest.mark.asyncio
    async def test_handle_missing_user(self):
        """Test handling when user doesn't exist"""
        user_id = "non-existent-user-id"

        with pytest.raises(Exception):
            await PermissionService.get_user_permissions(user_id)

    @pytest.mark.asyncio
    async def test_handle_missing_family_tree(self):
        """Test handling when family tree doesn't exist"""
        user_id = "test-user-id"
        family_tree_id = "non-existent-tree-id"

        with pytest.raises(Exception):
            await PermissionService.get_user_permission_for_tree(
                user_id, family_tree_id
            )

    @pytest.mark.asyncio
    async def test_handle_database_error_gracefully(self):
        """Test that database errors are handled gracefully"""
        user_id = "test-user-id"
        family_tree_id = "test-tree-id"

        with patch('backend.src.services.permissions.logger') as mock_logger:
            # Simulate database error
            with pytest.raises(Exception):
                await PermissionService.get_user_permission_for_tree(
                    user_id, family_tree_id
                )

            # Error should be logged
            assert mock_logger.error.call_count >= 1

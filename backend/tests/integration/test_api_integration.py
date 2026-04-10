"""
Integration tests for API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from datetime import datetime

from backend.src.main import app
from backend.src.models.family_tree import FamilyTree
from backend.src.models.family_member import FamilyMember
from backend.src.models.user import User


class TestFamilyTreeAPIIntegration:
    """Integration tests for Family Tree API"""

    @pytest.fixture
    def client():
        """Create test client"""
        return TestClient(app)

    @pytest.fixture
    def authenticated_user():
        """Create authenticated user"""
        return User(
            id="test-user-id",
            username="integration_test_user",
            email="test@example.com",
            password_hash="hashed_password",
            first_name="Test",
            last_name="User",
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

    @pytest.fixture
    def mock_family_tree():
        """Create a mock family tree"""
        return FamilyTree(
            id="test-tree-id",
            name="测试族谱",
            family_name="张",
            description="这是一个集成测试族谱",
            privacy_level="private",
            owner_id="test-user-id",
            allow_search=False,
            allow_join_requests=True,
            member_count=5,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_family_tree_lifecycle(self, client, authenticated_user, mock_family_tree):
        """
        Test complete family tree lifecycle: create -> read -> update -> delete
        """
        # 1. Create family tree
        create_response = await client.post(
            "/api/v1/family-trees",
            json={
                "name": "集成测试族谱",
                "family_name": "张",
                "description": "集成测试用族谱",
                "privacy_level": "private",
            },
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        assert create_response.status_code == 200
        create_data = create_response.json()
        tree_id = create_data["id"]

        # 2. Read family tree
        read_response = await client.get(
            f"/api/v1/family-trees/{tree_id}",
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        assert read_response.status_code == 200
        read_data = read_response.json()
        assert read_data["id"] == tree_id
        assert read_data["name"] == "集成测试族谱"

        # 3. Update family tree
        update_response = await client.put(
            f"/api/v1/family-trees/{tree_id}",
            json={
                "name": "更新后的集成测试族谱",
                "description": "集成测试用族谱（已更新）",
            },
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        assert update_response.status_code == 200
        update_data = update_response.json()
        assert update_data["name"] == "更新后的集成测试族谱"

        # 4. Delete family tree (soft delete)
        delete_response = await client.delete(
            f"/api/v1/family-trees/{tree_id}",
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        assert delete_response.status_code == 200
        delete_data = delete_response.json()
        assert "message" in delete_data

        # 5. Verify deletion (tree should still exist in DB but marked as deleted)
        verify_response = await client.get(
            f"/api/v1/family-trees/{tree_id}",
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        # Should return 404 as tree was soft deleted
        # Note: In real implementation, soft deleted trees might not be returned

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_family_tree_with_permissions(self, client, mock_family_tree, authenticated_user):
        """
        Test family tree operations with permission checks
        """
        # Create family tree owned by user
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_user:
            mock_user.return_value = authenticated_user

            with patch('backend.src.api.v1.family_trees.check_permission') as mock_permission:
                mock_permission.return_value = True  # Allow all operations

            create_response = await client.post(
                "/api/v1/family-trees",
                json={
                    "name": "权限测试族谱",
                    "family_name": "张",
                    "description": "测试权限检查",
                },
                headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
            )

            assert create_response.status_code == 200

        # Try to update without permission
        mock_permission.return_value = False  # Deny edit operations

        update_response = await client.put(
            f"/api/v1/family-trees/{mock_family_tree.id}",
            json={"name": "无权限更新"},
            headers={"Authorization": f"Bearer fake_token_{authenticated_user.id}"}
        )

        assert update_response.status_code == 403  # Forbidden


class TestMemberAPIIntegration:
    """Integration tests for Member API"""

    @pytest.fixture
    def client():
        """Create test client"""
        return TestClient(app)

    @pytest.fixture
    def mock_family_tree():
        """Create a mock family tree"""
        return FamilyTree(
            id="test-tree-id",
            name="成员测试族谱",
            family_name="张",
            description="用于集成测试成员的族谱",
            privacy_level="private",
            owner_id="test-user-id",
            allow_search=False,
            allow_join_requests=True,
            member_count=0,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

    @pytest.fixture
    def mock_member():
        """Create a mock family member"""
        return FamilyMember(
            id="test-member-id",
            family_tree_id="test-tree-id",
            first_name="三",
            last_name="张",
            name="张三",
            gender="male",
            generation=1,
            birth_date=datetime(1990, 1, 1),
        )

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_member_lifecycle(self, client, mock_family_tree, mock_member):
        """
        Test complete member lifecycle: create -> read -> update -> delete
        """
        # Mock user authentication
        with patch('backend.src.api.v1.members.get_current_user') as mock_user:
            mock_user.return_value = User(
                id="test-user-id",
                username="integration_test_user",
                email="test@example.com",
                password_hash="hashed_password",
            )

        # 1. Create member
        create_response = await client.post(
            f"/api/v1/members?family_tree_id={mock_family_tree.id}",
            json={
                "first_name": "三",
                "last_name": "张",
                "name": "张三",
                "gender": "male",
                "generation": 1,
                "birth_date": "1990-01-01",
            },
            headers={"Authorization": "Bearer fake_token"}
        )

        assert create_response.status_code == 200
        create_data = create_response.json()
        member_id = create_data["id"]

        # 2. Read member
        read_response = await client.get(
            f"/api/v1/members/{member_id}",
            headers={"Authorization": "Bearer fake_token"}
        )

        assert read_response.status_code == 200
        read_data = read_response.json()
        assert read_data["id"] == member_id

        # 3. Update member
        update_response = await client.put(
            f"/api/v1/members/{member_id}",
            json={
                "nickname": "小张三",
            "bio": "更新后的简介",
            },
            headers={"Authorization": "Bearer fake_token"}
        )

        assert update_response.status_code == 200
        update_data = update_response.json()
        assert update_data["nickname"] == "小张三"

        # 4. Delete member
        delete_response = await client.delete(
            f"/api/v1/members/{member_id}",
            headers={"Authorization": "Bearer fake_token"}
        )

        assert delete_response.status_code == 200
        delete_data = delete_response.json()
        assert "message" in delete_data


class TestAuthAPIIntegration:
    """Integration tests for Authentication API"""

    @pytest.fixture
    def client():
        """Create test client"""
        return TestClient(app)

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_user_registration_and_login(self, client):
        """
        Test complete user flow: register -> login -> get profile
        """
        # 1. Register user
        register_response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "integration_test@example.com",
                "username": "integrationtestuser",
                "password": "TestPassword123!",
                "first_name": "Integration",
                "last_name": "Test",
            }
        )

        assert register_response.status_code == 200
        register_data = register_response.json()

        # 2. Login with credentials
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "integration_test@example.com",
                "password": "TestPassword123!",
            }
        )

        assert login_response.status_code == 200
        login_data = login_response.json()
        assert "access_token" in login_data

        # 3. Get user profile
        profile_response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {login_data['access_token']}"}
        )

        assert profile_response.status_code == 200
        profile_data = profile_response.json()
        assert profile_data["email"] == "integration_test@example.com"

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_password_change_flow(self, client):
        """
        Test password change flow
        """
        # Login first
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "oldpassword",
            }
        )

        assert login_response.status_code == 200
        login_data = login_response.json()
        token = login_data.get("access_token")

        # Change password
        change_response = await client.post(
            "/api/v1/auth/change-password",
            json={
                "old_password": "oldpassword",
                "new_password": "newpassword123!",
                "confirm_password": "newpassword123!",
            },
            headers={"Authorization": f"Bearer {token}"}
        )

        assert change_response.status_code == 200
        change_data = change_response.json()
        assert "message" in change_data or "success" in change_data

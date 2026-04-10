"""
Unit tests for family trees API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import uuid

from backend.src.main import app
from backend.src.models.family_tree import FamilyTree, PrivacyLevel
from backend.src.models.user import User


class TestFamilyTreesAPI:
    """Test family trees API endpoints"""

    @pytest.fixture
    def client():
        """Create test client"""
        return TestClient(app)

    @pytest.fixture
    def mock_user():
        """Create mock authenticated user"""
        return User(
            id="test-user-id",
            username="testuser",
            email="test@example.com",
            first_name="Test",
            last_name="User",
            password_hash="hashed_password",
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

    @pytest.fixture
    def mock_family_tree():
        """Create mock family tree"""
        return FamilyTree(
            id=str(uuid.uuid4()),
            name="张氏族谱",
            family_name="张",
            description="这是一个测试族谱",
            privacy_level="private",
            owner_id="test-user-id",
            allow_search=False,
            allow_join_requests=True,
            member_count=10,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

    def test_create_family_tree_unauthenticated(self, client):
        """Test creating family tree without authentication"""
        response = client.post("/api/v1/family-trees", json={})

        # Should return 401 Unauthorized
        assert response.status_code == 401

    def test_create_family_tree_missing_name(self, client):
        """Test creating family tree without name"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_user:
            mock_user.return_value = Mock()

            response = client.post(
                "/api/v1/family-trees",
                json={
                    "family_name": "张",
                }
            )

        assert response.status_code == 422  # Validation error

    def test_create_family_tree_success(self, client, mock_user):
        """Test successful family tree creation"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            mock_session.return_value.__enter__ = Mock()
            mock_session.return_value.__exit__ = Mock()

            # Mock the database query and add
            mock_add = Mock()
            mock_session.return_value.__enter__.return_value.add = mock_add
            mock_add.return_value.add.return_value = Mock(
                id=str(uuid.uuid4()),
                name="张氏族谱",
                family_name="张",
            )

            response = client.post(
                "/api/v1/family-trees",
                json={
                    "name": "张氏族谱",
                    "family_name": "张",
                    "description": "测试族谱",
                    "privacy_level": "private",
                }
            )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "张氏族谱"
        assert data["family_name"] == "张"
        assert "id" in data

    def test_get_family_trees_unauthenticated(self, client):
        """Test getting family trees without authentication"""
        response = client.get("/api/v1/family-trees")

        assert response.status_code == 401

    def test_get_family_trees_success(self, client, mock_user, mock_family_tree):
        """Test getting family trees list"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.all.return_value = [mock_family_tree]

            response = client.get("/api/v1/family-trees")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_get_family_trees_with_pagination(self, client, mock_user, mock_family_tree):
        """Test getting family trees with pagination"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query with pagination
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.offset.return_value.limit.return_value.all.return_value = [mock_family_tree]

            response = client.get("/api/v1/family-trees?skip=0&limit=10")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_family_trees_with_search(self, client, mock_user, mock_family_tree):
        """Test getting family trees with search filter"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query with search
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.filter.return_value.all.return_value = [mock_family_tree]

            response = client.get("/api/v1/family-trees?search=张")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_family_tree_by_id_unauthenticated(self, client):
        """Test getting family tree by ID without authentication"""
        family_tree_id = str(uuid.uuid4())
        response = client.get(f"/api/v1/family-trees/{family_tree_id}")

        assert response.status_code == 401

    def test_get_family_tree_by_id_not_found(self, client, mock_user):
        """Test getting non-existent family tree"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query that returns None
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.first.return_value = None

            response = client.get("/api/v1/family-trees/nonexistent-id")

        assert response.status_code == 404

    def test_get_family_tree_by_id_success(self, client, mock_user, mock_family_tree):
        """Test getting family tree by ID successfully"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query that returns the tree
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.first.return_value = mock_family_tree

            response = client.get(f"/api/v1/family-trees/{mock_family_tree.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(mock_family_tree.id)
        assert data["name"] == "张氏族谱"
        assert data["family_name"] == "张"

    def test_update_family_tree_unauthenticated(self, client):
        """Test updating family tree without authentication"""
        family_tree_id = str(uuid.uuid4())
        response = client.put(f"/api/v1/family-trees/{family_tree_id}", json={})

        assert response.status_code == 401

    def test_update_family_tree_not_owner(self, client, mock_user):
        """Test updating family tree without owner permission"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.check_permission') as mock_permission:
            mock_permission.return_value = False  # No permission

            family_tree_id = str(uuid.uuid4())
            response = client.put(f"/api/v1/family-trees/{family_tree_id}", json={"name": "新名称"})

        assert response.status_code == 403

    def test_update_family_tree_success(self, client, mock_user, mock_family_tree):
        """Test successful family tree update"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query and update
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.first.return_value = mock_family_tree

            response = client.put(
                f"/api/v1/family-trees/{mock_family_tree.id}",
                json={
                    "name": "更新后的族谱",
                    "description": "新的描述",
                }
            )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "更新后的族谱"

    def test_delete_family_tree_unauthenticated(self, client):
        """Test deleting family tree without authentication"""
        family_tree_id = str(uuid.uuid4())
        response = client.delete(f"/api/v1/family-trees/{family_tree_id}")

        assert response.status_code == 401

    def test_delete_family_tree_not_owner(self, client, mock_user):
        """Test deleting family tree without owner permission"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.check_permission') as mock_permission:
            mock_permission.return_value = False  # No permission

            family_tree_id = str(uuid.uuid4())
            response = client.delete(f"/api/v1/family-trees/{family_tree_id}")

        assert response.status_code == 403

    def test_delete_family_tree_success(self, client, mock_user, mock_family_tree):
        """Test successful family tree deletion (soft delete)"""
        with patch('backend.src.api.v1.family_trees.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

        with patch('backend.src.api.v1.family_trees.get_db_session') as mock_session:
            # Mock database query and update
            mock_query = Mock()
            mock_session.return_value.__enter__.return_value.query = mock_query
            mock_query.return_value.filter_by.return_value.first.return_value = mock_family_tree

            response = client.delete(f"/api/v1/family-trees/{mock_family_tree.id}")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "删除成功" in data["message"]

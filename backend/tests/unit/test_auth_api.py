"""
Unit tests for authentication API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from datetime import datetime

from backend.src.main import app
from backend.src.models.user import User


class TestAuthAPI:
    """Test authentication API endpoints"""

    @pytest.fixture
    def client():
        """Create test client"""
        return TestClient(app)

    @pytest.fixture
    def mock_user():
        """Create mock user"""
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

    def test_login_missing_fields(self, client):
        """Test login with missing fields"""
        response = client.post(
            "/api/v1/auth/login",
            json={}
        )

        assert response.status_code == 422  # Validation error

    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "wrongpassword"
            }
        )

        # Should return 401 Unauthorized
        assert response.status_code == 401

    def test_login_success(self, client, mock_user):
        """Test successful login"""
        # Mock database query
        with patch('backend.src.api.v1.auth.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

            response = client.post(
                "/api/v1/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "correctpassword"
                }
            )

            # Should return 200 with token
            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data
            assert "user" in data

    def test_register_missing_fields(self, client):
        """Test registration with missing required fields"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "password123",
            }
        )

        assert response.status_code == 422

    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email"""
        # Mock database query that finds existing user
        with patch('backend.src.api.v1.auth.get_db_session') as mock_session:
            # This would typically find an existing user
            pass

        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "existing@example.com",
                "username": "newuser",
                "password": "password123",
                "first_name": "Test",
                "last_name": "User",
            }
        )

        # Should return 400 Bad Request
        assert response.status_code == 400

    def test_register_weak_password(self, client):
        """Test registration with weak password"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "username": "newuser",
                "password": "123",  # Too short
                "first_name": "Test",
                "last_name": "User",
            }
        )

        assert response.status_code == 422  # Validation error

    def test_register_success(self, client):
        """Test successful registration"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "new@example.com",
                "username": "newuser",
                "password": "securepassword123",
                "first_name": "Test",
                "last_name": "User",
            }
        )

        # Should return 200 with user data and token
        assert response.status_code == 200
        data = response.json()
        assert "message" in data or "access_token" in data

    def test_get_current_user_unauthenticated(self, client):
        """Test getting current user without authentication"""
        response = client.get("/api/v1/auth/me")

        # Should return 401 Unauthorized
        assert response.status_code == 401

    def test_get_current_user_authenticated(self, client, mock_user):
        """Test getting current user with authentication"""
        with patch('backend.src.api.v1.auth.get_current_user') as mock_get_user:
            mock_get_user.return_value = mock_user

            response = client.get("/api/v1/auth/me")

            assert response.status_code == 200
            data = response.json()
            assert data["id"] == "test-user-id"
            assert data["email"] == "test@example.com"

    def test_logout(self, client):
        """Test logout endpoint"""
        response = client.post("/api/v1/auth/logout")

        # Logout should always succeed
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    def test_change_password_missing_old_password(self, client):
        """Test password change without old password"""
        # This would be tested with authentication
        response = client.post(
            "/api/v1/auth/change-password",
            json={
                "new_password": "newpassword123",
            }
        )

        # Should return 422 Validation error
        assert response.status_code == 422

    def test_change_password_short_new_password(self, client):
        """Test password change with short new password"""
        response = client.post(
            "/api/v1/auth/change-password",
            json={
                "old_password": "oldpassword",
                "new_password": "123",  # Too short
            }
        )

        assert response.status_code == 422

    def test_change_password_unauthenticated(self, client):
        """Test password change without authentication"""
        response = client.post(
            "/api/v1/auth/change-password",
            json={
                "old_password": "oldpassword",
                "new_password": "newpassword123",
            }
        )

        # Should return 401 Unauthorized
        assert response.status_code == 401

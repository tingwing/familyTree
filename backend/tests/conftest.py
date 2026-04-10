"""
测试配置和共享 fixtures
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
import uuid

from backend.src.models.user import User
from backend.src.models.family_tree import FamilyTree
from backend.src.models.family_member import FamilyMember


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    from fastapi.testclient import TestClient
    from backend.src.main import app
    return TestClient(app)


@pytest.fixture
def mock_authenticated_user():
    """Create a mock authenticated user"""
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
        subscription_tier="free",
    )


@pytest.fixture
def mock_database_session():
    """Create a mock database session"""
    session = Mock()
    session.query = Mock()
    session.add = Mock()
    session.commit = Mock()
    session.refresh = Mock()
    session.delete = Mock()
    session.flush = Mock()
    session.__enter__ = Mock(return_value=session)
    session.__exit__ = Mock(return_value=None)
    return session


@pytest.fixture
def mock_family_tree():
    """Create a mock family tree"""
    return FamilyTree(
        id=str(uuid.uuid4()),
        name="测试族谱",
        family_name="张",
        description="这是一个测试族谱",
        privacy_level="private",
        owner_id="test-user-id",
        allow_search=False,
        allow_join_requests=True,
        member_count=5,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )


@pytest.fixture
def mock_family_member():
    """Create a mock family member"""
    return FamilyMember(
        id=str(uuid.uuid4()),
        family_tree_id="test-tree-id",
        first_name="三",
        last_name="张",
        name="张三",
        gender="male",
        generation=1,
        birth_date=datetime(1990, 1, 1),
    )


# Mock database context manager
@pytest.fixture
def mock_get_db_session():
    """Create a mock get_db_session function"""
    with patch('backend.src.api.middleware.auth.get_current_user') as mock_user:
        mock_user.return_value = mock_authenticated_user()

        with patch('backend.src.db.connection.get_db_session') as mock_session:
            mock_session.return_value = mock_database_session()
            yield mock_database_session()


# Event loop for async tests
@pytest.fixture
def event_loop_policy():
    """Event loop policy for async tests"""
    return asyncio.get_event_loop_policy()


# Quality gates configuration
@pytest.fixture
def quality_gates_config():
    """Test quality gates configuration"""
    return {
        "unit_test_coverage": {
            "minimum": 0.70,
            "description": "单元测试覆盖率必须 >= 70%"
        },
        "integration_test_coverage": {
            "minimum": 0.40,
            "description": "集成测试覆盖率必须 >= 40%"
        },
        "e2e_test_pass_rate": {
            "minimum": 0.95,
            "description": "E2E测试通过率必须 >= 95%"
        },
        "performance_p95_latency": {
            "maximum": 0.5,
            "description": "P95响应时间必须 <= 500ms"
        },
        "security_vulnerabilities": {
            "maximum": 0,
            "description": "不能有高危安全漏洞"
        }
    }

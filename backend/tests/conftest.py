"""
测试配置和共享 fixtures
"""

import asyncio
import pytest
import pytest_asyncio
from typing import AsyncGenerator, Generator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from httpx import AsyncClient, ASGITransport

from backend.src.models import Base
from backend.src.config.settings import settings


# 测试数据库 URL
TEST_DATABASE_URL = "postgresql+asyncpg://familytree:testpassword@localhost:5432/familytree_test"

# 创建异步引擎
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True
)

# 创建会话工厂
TestSessionLocal = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def setup_database():
    """设置测试数据库（会话范围）"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(setup_database) -> AsyncGenerator[AsyncSession, None]:
    """创建数据库会话（测试范围）"""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """创建测试 HTTP 客户端"""

    # 覆盖数据库依赖
    from backend.src.api import main
    from backend.src.utils.database import get_db

    async def override_get_db():
        yield db_session

    main.app.dependency_overrides[get_db] = override_get_db

    # 创建测试客户端
    async with AsyncClient(
        app=main.app,
        base_url="http://testserver"
    ) as ac:
        yield ac

    # 清理依赖覆盖
    main.app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client: AsyncClient) -> dict:
    """创建认证头"""
    async def create_test_user_and_get_token():
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "TestPassword123!",
                "name": "Test User"
            }
        )
        assert response.status_code == 200
        data = response.json()
        return data["data"]["access_token"]

    return pytest.mark.asyncio(create_test_user_and_get_token)


@pytest_asyncio.fixture
async def test_user(client: AsyncClient) -> dict:
    """创建测试用户"""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "TestPassword123!",
            "name": "Test User"
        }
    )
    assert response.status_code == 200
    return response.json()["data"]


@pytest_asyncio.fixture
async def test_family_tree(db_session: AsyncSession, test_user: dict) -> dict:
    """创建测试族谱"""
    from backend.src.models.family_tree import FamilyTree

    family_tree = FamilyTree(
        owner_id=test_user["id"],
        name="测试族谱",
        family_name="张",
        description="用于测试的族谱"
    )

    db_session.add(family_tree)
    await db_session.commit()
    await db_session.refresh(family_tree)

    return {
        "id": str(family_tree.id),
        "owner_id": str(family_tree.owner_id),
        "name": family_tree.name
    }


@pytest_asyncio.fixture
async def test_member(db_session: AsyncSession, test_family_tree: dict, test_user: dict) -> dict:
    """创建测试成员"""
    from backend.src.models.family_member import FamilyMember
    import uuid

    member = FamilyMember(
        family_tree_id=uuid.UUID(test_family_tree["id"]),
        created_by=uuid.UUID(test_user["id"]),
        name="张三",
        gender="male",
        generation=5,
        birth_date="1980-01-01"
    )

    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)

    return {
        "id": str(member.id),
        "name": member.name,
        "gender": member.gender,
        "generation": member.generation
    }


@pytest.fixture
def cache_instance():
    """创建缓存实例（用于测试）"""
    from backend.src.utils.cache import ThreeTierCache, L1Cache
    from unittest.mock import Mock

    # 创建模拟的 Redis
    mock_redis = Mock()

    # 创建 L1 缓存
    l1_cache = L1Cache(default_ttl=60)

    # 创建三级缓存
    cache = ThreeTierCache.__new__(ThreeTierCache)
    cache.l1 = l1_cache
    cache.redis = mock_redis
    cache.l2_ttl = 1800
    cache.prefix = "ft:"

    return cache


@pytest.fixture
def quality_gates_config():
    """测试质量门禁配置"""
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
            "description": "E2E 测试通过率必须 >= 95%"
        },
        "performance_p95_latency": {
            "maximum": 0.5,
            "description": "P95 响应时间必须 <= 500ms"
        },
        "security_vulnerabilities": {
            "maximum": 0,
            "description": "不能有高危安全漏洞"
        }
    }

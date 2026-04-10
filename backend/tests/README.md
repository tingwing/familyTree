# 测试指南：多家族族谱 SaaS 平台

**版本**: v1.0 | **创建日期**: 2026-04-10

---

## 📋 目录

- [快速开始](#快速开始)
- [测试环境搭建](#测试环境搭建)
- [运行测试](#运行测试)
- [编写测试](#编写测试)
- [CI/CD 流程](#cicd-流程)
- [常见问题](#常见问题)

---

## 快速开始

### 1. 克隆项目并设置环境

```bash
# 克隆项目
git clone https://github.com/your-org/family-tree.git
cd family-tree

# 创建 Python 虚拟环境
cd backend
python -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install pytest pytest-asyncio pytest-cov pytest-timeout

# 切换到前端目录
cd ../frontend

# 安装前端依赖
npm ci
```

### 2. 启动测试环境

```bash
# 启动测试数据库和 Redis
docker-compose -f docker-compose.test.yml up -d

# 验证服务状态
docker-compose -f docker-compose.test.yml ps
```

### 3. 运行测试

```bash
# 运行所有单元测试
cd backend
pytest tests/unit/ -v

# 运行特定测试套件
pytest tests/unit/test_cache_system.py -v

# 运行带覆盖率的测试
pytest tests/unit/ --cov=src --cov-report=html

# 运行性能测试
locust -f tests/performance/locustfile.py --headless -u 100 -r 10
```

---

## 测试环境搭建

### Docker Compose 测试配置

```yaml
# docker-compose.test.yml
version: '3.8'

services:
  postgres-test:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: familytree_test
      POSTGRES_USER: familytree
      POSTGRES_PASSWORD: testpassword
    ports:
      - "5433:5432"
    volumes:
      - postgres_test_data:/var/lib/postgresql/data
    healthcheck:
      test: ["pg_isready", "-U", "familytree"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis-test:
    image: redis:7-alpine
    ports:
      - "6380:6379"
    volumes:
      - redis_test_data:/data
    healthcheck:
      test: ["redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_test_data:
  redis_test_data:
```

### 启动测试环境

```bash
# 启动测试环境
docker-compose -f docker-compose.test.yml up -d

# 查看日志
docker-compose -f docker-compose.test.yml logs -f

# 停止测试环境
docker-compose -f docker-compose.test.yml down

# 清理数据
docker-compose -f docker-compose.test.yml down -v
```

---

## 运行测试

### 单元测试

```bash
# 运行所有单元测试
pytest tests/unit/ -v

# 运行特定测试文件
pytest tests/unit/test_cache_system.py -v

# 运行特定测试类
pytest tests/unit/test_cache_system.py::TestCacheConsistency -v

# 运行特定测试方法
pytest tests/unit/test_cache_system.py::TestCacheConsistency::test_l1_cache_hit -v

# 运行带标记的测试
pytest tests/unit/ -m "cache" -v

# 并行运行测试（需要 pytest-xdist）
pytest tests/unit/ -n auto

# 运行失败重试
pytest tests/unit/ --reruns 3
```

### 集成测试

```bash
# 运行所有集成测试
pytest tests/integration/ -v

# 运行 API 集成测试
pytest tests/integration/test_api/ -v
```

### E2E 测试

```bash
# 安装 Playwright
cd frontend
npm ci
npx playwright install --with-deps

# 运行所有 E2E 测试
npm run test:e2e

# 运行特定测试文件
npx playwright test tests/e2e/test_user_journeys.spec.ts

# 运行调试模式
npx playwright test --debug tests/e2e/test_user_journeys.spec.ts

# 运行测试并生成报告
npx playwright test --reporter=html tests/e2e/
```

### 性能测试

```bash
# 运行负载测试
locust -f tests/performance/locustfile.py --headless -u 500 -r 10

# 运行基准测试
pytest tests/performance/test_benchmarks.py -v

# 运行 Locust Web UI
locust -f tests/performance/locustfile.py --headless -u 100 -r 5 --html
# 然后打开浏览器访问 http://localhost:8089
```

### 安全测试

```bash
# 运行 Bandit 静态分析
cd backend
bandit -r src/ -f json -o tests/security/bandit-report.json

# 运行 Safety 依赖检查
safety check --json > tests/security/safety-report.json

# 运行 OWASP ZAP 扫描
zap-baseline.py -t tests/security/zap-results http://localhost:8000
```

---

## 编写测试

### 单元测试示例

```python
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

class TestFeature:
    """功能测试示例"""

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_feature_success(self, mock_dependency):
        """测试功能成功场景"""
        # Arrange（准备）
        mock_dependency.get_data.return_value = "test_data"

        # Act（执行）
        result = await feature_function()

        # Assert（断言）
        assert result == "expected_result"
        mock_dependency.get_data.assert_awaited_once()

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_feature_failure(self, mock_dependency):
        """测试功能失败场景"""
        # Arrange（准备）
        mock_dependency.get_data.side_effect = Exception("Test error")

        # Act（执行）
        with pytest.raises(Exception):
            await feature_function()

        # Assert（断言）
        mock_dependency.get_data.assert_awaited_once()
```

### 集成测试示例

```python
import pytest
from httpx import AsyncClient

class TestAPIIntegration:
    """API 集成测试示例"""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_create_family_tree_integration(self, db_session):
        """测试创建族谱 API 集成"""
        # Arrange（准备）
        async with AsyncClient(app=app, base_url="http://test") as client:
            test_user = await create_test_user(client)

            data = {
                "name": "测试族谱",
                "family_name": "张",
                "description": "用于测试的族谱"
            }

            # Act（执行）
            response = await client.post(
                "/api/v1/family-trees",
                json=data,
                headers={"Authorization": f"Bearer {test_user['token']}"}
            )

            # Assert（断言）
            assert response.status_code == 200

            result = response.json()
            assert "data" in result
            assert result["data"]["name"] == "测试族谱"

            # 验证数据库
            query = select(FamilyTree).where(FamilyTree.id == result["data"]["id"])
            db_result = await db_session.execute(query)
            family_tree = db_result.scalar_one()
            assert family_tree is not None
```

### E2E 测试示例

```typescript
// tests/e2e/test_user_journeys.spec.ts
import { test, expect } from '@playwright/test';

test('创建族谱完整流程', async ({ page }) => {
  // 1. 登录
  await page.goto('/login');
  await page.fill('input[name="email"]', 'test@example.com');
  await page.fill('input[name="password"]', 'TestPassword123!');
  await page.click('button[type="submit"]');
  await page.waitForURL('/dashboard');

  // 2. 创建族谱
  await page.click('text=创建族谱');
  await page.fill('input[name="name"]', '张家族谱');
  await page.fill('input[name="family_name"]', '张');
  await page.click('button[type="submit"]');

  // 3. 验证族谱创建成功
  await page.waitForSelector('text=张家族谱');
  const element = page.locator('text=张家族谱');
  await expect(element).toBeVisible();
});
```

---

## CI/CD 流程

### 触发条件

```yaml
# 自动触发
- 代码提交到 develop 分支：运行所有测试
- 创建 Pull Request：运行所有测试
- 合并到 main 分支：运行所有测试 + 部署到 production

# 手动触发
- 性能测试：手动触发
- 安全扫描：手动触发
- 部署：手动触发
```

### 测试执行顺序

1. **静态检查**（并行）:
   - 单元测试（后端）
   - 单元测试（前端）
   - 静态安全分析（后端）

2. **集成测试**（依赖后端）:
   - API 集成测试

3. **E2E 测试**（依赖前端）:
   - 用户旅程测试

4. **质量门禁**（依赖所有测试）:
   - 覆盖率检查
   - 性能检查
   - 安全检查

5. **部署**（依赖质量门禁通过）:
   - 部署到 staging
   - 部署到 production

---

## 常见问题

### Q1: 测试数据库连接失败

**问题**: `psycopg2.OperationalError: could not connect to server`

**解决**:
```bash
# 检查 PostgreSQL 容器状态
docker-compose -f docker-compose.test.yml ps

# 重启 PostgreSQL
docker-compose -f docker-compose.test.yml restart postgres-test

# 查看日志
docker-compose -f docker-compose.test.yml logs postgres-test
```

### Q2: 测试超时

**问题**: 测试执行时间过长导致超时

**解决**:
```bash
# 增加超时时间
pytest tests/unit/ --timeout=300

# 跳过慢速测试
pytest tests/unit/ -m "not slow"

# 并行运行测试
pytest tests/unit/ -n auto
```

### Q3: 覆盖率收集失败

**问题**: `CoverageWarning: No data was collected`

**解决**:
```bash
# 检查测试文件路径
pytest tests/unit/ --cov=src --collect-only

# 验证测试文件命名规范
# 测试文件应该以 test_*.py 命名

# 运行特定测试文件
pytest tests/unit/test_feature.py --cov=backend.src.services.feature
```

### Q4: E2E 测试失败

**问题**: Playwright 测试在 CI 环境中失败

**解决**:
```typescript
// 使用非 headless 模式进行调试
test('测试示例', async ({ page, browserName }) => {
  if (browserName === 'chromium') {
    // 仅在 Chrome 中使用非 headless 模式
    await page.goto('/login', { headless: false });
  }
});

// 增加等待时间
await page.waitForSelector('button[type="submit"]', { timeout: 10000 });
await page.click('button[type="submit"]');
```

---

## 最佳实践

### 1. 测试命名规范

```python
# ✅ 好的命名
def test_cache_hit_returns_value():
    pass

def test_cache_miss_returns_none():
    pass

def test_concurrent_update_detects_conflict():
    pass

# ❌ 不好的命名
def test1():
    pass

def test_feature():
    pass
```

### 2. 测试结构规范

```python
class TestFeature:
    """测试类文档"""

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_feature_success(self, fixture):
        """
        测试功能成功场景
        
        Args:
            fixture: 测试 fixture
        
        Given: 某个前置条件
        When: 执行某个操作
        Then: 验证某个结果
        """
        # Arrange
        # Act
        # Assert
```

### 3. Fixture 使用规范

```python
# ✅ 好的 fixture 使用
@pytest.fixture
async def test_data(db_session):
    """创建测试数据"""
    data = await create_test_data(db_session)
    yield data
    # 清理
    await db_session.delete(data)

@pytest.mark.asyncio
async def test_feature(test_data):
    """使用 fixture"""
    result = await feature_function(test_data)
    assert result == "expected"
```

---

**文档更新日期**: 2026-04-10
**下次更新**: 根据实际测试进展动态调整

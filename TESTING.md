# 测试指南 - 多家族族谱 SaaS 平台

本文档提供了完整的测试指南和最佳实践。

## 📊 测试覆盖率目标

| 模块类型 | 目标覆盖率 | 当前进度 |
|---------|------------|---------|
| 后端 Model 层 | 80% | ✅ 已实现 |
| 后端 Service 层 | 75% | 🚧 进行中 |
| 后端 API 层 | 70% | ✅ 已实现 |
| 后端 Utils 层 | 80% | ✅ 已实现 |
| 前端 Components 层 | 75% | 🚧 进行中 |
| 前端 Services 层 | 70% | 🚧 进行中 |
| 前端 Utils 层 | 80% | ✅ 已实现 |
| 前端 Hooks 层 | 70% | 🚧 进行中 |

## 📁 已实现的测试文件

### 后端单元测试（8个文件）

```
backend/tests/unit/
├── test_models.py                    ✅ 数据模型测试
├── test_family_tree_service.py          ✅ 族谱服务测试
├── test_member_service.py              ✅ 成员服务测试
├── test_family_trees_api.py            ✅ 族谱API测试
├── test_auth_api.py                 ✅ 认证API测试
├── test_join_request_service.py         ✅ 加入请求服务测试
├── test_permission_service.py           ✅ 权限服务测试
├── test_export_service.py             ✅ 导出服务测试
├── test_cache_system.py                ✅ 缓存系统测试
└── test_concurrent.py                  ✅ 并发测试
```

### 前端单元测试（4个文件）

```
frontend/tests/unit/
├── auth.test.ts                      ✅ 认证服务测试
├── family_trees.test.ts               ✅ 族谱服务测试
├── store.test.ts                      ✅ UI状态存储测试
└── validation.test.ts                 ✅ 验证工具测试
```

### 集成测试

```
backend/tests/integration/
└── test_api_integration.py            ✅ API集成测试
```

## 🚀 运行测试

### 后端测试

```bash
# 运行所有测试
cd backend
python3 -m pytest tests/ -v

# 运行特定测试文件
python3 -m pytest tests/unit/test_family_tree_service.py -v

# 运行特定测试用例
python3 -m pytest tests/ -k "test_create_member" -v

# 生成覆盖率报告
python3 -m pytest tests/ --cov=src --cov-report=html

# 只运行集成测试
python3 -m pytest tests/integration/ -v
```

### 前端测试

```bash
# 运行所有测试
cd frontend
npm test

# 运行测试并查看UI
npm run test:ui

# 生成覆盖率报告
npm run test:coverage

# 运行特定测试文件
npm test auth.test.ts
```

## 📋 测试用例示例

### 后端单元测试示例

```python
# 1. 测试正常流程
@pytest.mark.asyncio
async def test_create_member_success():
    """测试成功创建成员"""
    member = await MemberService.create_member(tree_id, user_id, member_data)
    assert member.id is not None
    assert member.name == "张三"

# 2. 测试边界情况
@pytest.mark.asyncio
async def test_create_member_with_max_name():
    """测试创建成员时名称最大长度"""
    long_name = "张" * 100
    with pytest.raises(ValidationError):
        await MemberService.create_member(tree_id, user_id, {"name": long_name})

# 3. 测试错误处理
@pytest.mark.asyncio
async def test_create_member_with_invalid_data():
    """测试使用无效数据创建成员"""
    with pytest.raises(Exception):
        await MemberService.create_member(tree_id, user_id, invalid_data)
```

### 前端单元测试示例

```typescript
// 1. 测试正常流程
it('should successfully login with valid credentials', async () => {
  const result = await login('test@example.com', 'password123');
  expect(result).toHaveProperty('access_token');
});

// 2. 测试边界情况
it('should reject password too short', async () => {
  await expect(
    login('test@example.com', 'short')
  ).rejects.toThrow('Password too short');
});

// 3. 测试错误处理
it('should handle network error', async () => {
  mockApi.get.mockRejectedValue(new Error('Network error'));
  await expect(
    getFamilyTree('tree-id')
  ).rejects.toThrow('Network error');
});
```

## 🧪 测试最佳实践

### 1. 测试独立性

**原则**: 每个测试应该独立运行，不依赖其他测试的状态。

```python
# ✅ 好的做法 - 使用fixture
@pytest.fixture
async def test_user():
    return User(id="test-id", name="测试用户")

async def test_operation(test_user):
    result = await perform_operation(test_user.id)
    assert result is not None

# ❌ 不好的做法 - 依赖前一个测试
test_user = None

async def test_setup():
    global test_user = User(id="test-id")

async def test_operation():
    result = await perform_operation(test_user.id)
    assert result is not None
```

### 2. 测试覆盖率

**要求**:
- 所有公共方法必须有测试
- 边界情况必须覆盖
- 错误处理必须覆盖

**检查清单**:
- [ ] 成功路径
- [ ] 失败路径
- [ ] 边界值（最小、最大）
- [ ] 异常输入
- [ ] 并发场景

### 3. Mock 策略

**原则**: Mock外部依赖，确保测试稳定性。

```python
# ✅ 使用unittest.mock.patch
from unittest.mock import patch

@patch('backend.src.services.member.logger')
async def test_operation():
    result = await MemberService.create_member(...)
    # logger不会影响测试结果

# ❌ 直接修改全局状态
import backend.src.services.member as member_module
member_module.logger = MockLogger()
# 这会影响其他测试
```

### 4. 异步测试处理

```python
# ✅ 使用pytest.mark.asyncio
@pytest.mark.asyncio
async def test_async_operation():
    result = await async_function()
    assert result is not None

# ❌ 忘记标记异步测试
def test_async_operation():
    result = await async_function()  # 可能挂起
    assert result is not None
```

## 📊 CI/CD 集成

### GitLab CI 配置

```yaml
# .gitlab-ci.yml
test:backend:
  stage: test
  script:
    - cd backend
    - pip install -r requirements.txt
    - python3 -m pytest tests/ --cov=src --cov-report=xml
  coverage: '/^Lines\s*:\s*(\d+\.\d+)%/'
  artifacts:
    paths:
      - backend/coverage/

test:frontend:
  stage: test
  script:
    - cd frontend
    - npm ci
    - npm run test:coverage
  coverage: '/^Lines\s*:\s*(\d+\.\d+)%/'
  artifacts:
    paths:
      - frontend/coverage/
```

### GitHub Actions 配置

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        os: [ubuntu-latest]
        node: [18.x]
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run backend tests
        run: python3 -m pytest tests/ --cov=src --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./backend/coverage.xml
```

## 🔍 调试测试

### 调试单个测试

```bash
# 后端
python3 -m pytest tests/unit/test_family_tree_service.py::TestFamilyTreeService::test_create_family_tree_success -v -s

# 前端
npm test -- --run auth.test.ts -- --inspect-brk
```

### 调试所有测试

```bash
# 后端 - 挂起所有测试
python3 -m pytest tests/ -v -x

# 前端 - 使用调试模式
npm test -- --run --inspect-brk
```

### 查看详细输出

```bash
# 显示测试执行时间
python3 -m pytest tests/ --durations=10

# 显示最慢的10个测试

# 显示测试统计
python3 -m pytest tests/ -v --tb=short
```

## 📈 性能测试

### 后端性能测试

```python
# 测试数据库查询性能
@pytest.mark.benchmark
def test_get_members_performance(benchmark):
    result = benchmark(MemberService.get_members_for_family_tree, iterations=1000)
    assert len(result) > 0

# 运行性能测试
python3 -m pytest tests/ --benchmark-only
```

### 前端性能测试

```typescript
// 测试组件渲染性能
import { performance } from 'perf_hooks';

it('should render member list efficiently', () => {
  const start = performance.now();

  render(<MemberList members={members} />);

  const duration = performance.now() - start;

  expect(duration).toBeLessThan(100); // 应该在100ms内完成
});
```

## 🐛 常见问题解决

### 测试数据库连接失败

**问题**: 测试无法连接数据库

**解决**:
```python
# 使用内存数据库进行测试
@pytest.fixture
async def test_db():
    return create_test_db()  # 使用SQLite内存数据库

async def test_with_test_db(test_db):
    result = await operation(test_db)
    assert result is not None
```

### 测试超时

**问题**: 测试因为超时而失败

**解决**:
```python
# 增加超时设置
@pytest.mark.asyncio
@pytest.mark.timeout(10)  # 10秒超时
async def test_slow_operation():
    result = await slow_operation()
    assert result is not None
```

### 测试依赖冲突

**问题**: 不同测试之间有依赖冲突

**解决**:
```python
# 使用独立的fixture
@pytest.fixture
def isolated_user():
    # 每次返回新实例
    return User(id=f"user-{uuid.uuid()}")

# 而不是共享状态
shared_user = None
```

## ✅ 测试完成检查清单

在合并代码到主分支前，确保：

- [ ] 所有单元测试通过（100% pass rate）
- [ ] 无跳过的测试（no skipped tests）
- [ ] 无挂起的测试（no xfailed tests）
- [ ] 测试覆盖率达标（后端70%，前端70%）
- [ ] 集成测试通过
- [ ] E2E测试通过
- [ ] 性能测试通过基准线
- [ ] 代码质量检查通过（linting）

## 📚 参考资料

- [pytest文档](https://docs.pytest.org/)
- [Vitest文档](https://vitest.dev/)
- [Python测试最佳实践](https://docs.python-guide.org/writing/tests/)
- [TypeScript测试](https://jestjs.io/docs/getting-started-testing)
- [测试覆盖率工具](https://coverage.readthedocs.io/)

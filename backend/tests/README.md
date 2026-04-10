# 后端测试文档

## 测试概述

本项目的测试分为以下几个层次：

### 1. 单元测试 (Unit Tests)
- **位置**: `tests/unit/`
- **目标覆盖率**: 70%
- **测试对象**: 数据模型、API端点、服务层
- **运行方式**: Python unittest + pytest

### 2. 集成测试 (Integration Tests)
- **位置**: `tests/integration/`
- **目标覆盖率**: 40%
- **测试对象**: API端点集成、数据库集成
- **运行方式**: pytest-asyncio

### 3. 端到端测试 (E2E Tests)
- **位置**: `tests/e2e/`
- **目标**: 验证完整用户流程
- **测试对象**: 完整用户旅程
- **运行方式**: Playwright

## 快速开始

### 环境要求
- Python 3.11+
- PostgreSQL 15+ (运行测试数据库)
- 测试依赖 (见 requirements.txt)

### 安装依赖
```bash
pip install pytest pytest-asyncio pytest-cov pytest-mock
```

### 运行测试

#### 使用测试脚本 (推荐)
```bash
cd backend
./run_tests.sh
```

测试脚本提供以下选项：
1. 运行单元测试
2. 运行集成测试
3. 运行所有测试
4. 查看测试覆盖率
5. 退出

#### 手动运行测试

```bash
# 运行所有单元测试
pytest tests/unit/ -v

# 运行单元测试并生成覆盖率报告
pytest tests/unit/ --cov=src --cov-report=html --cov-report=term-missing

# 运行特定测试文件
pytest tests/unit/test_models.py -v

# 运行集成测试
pytest tests/integration/ -v --asyncio-mode=auto

# 运行所有测试
pytest tests/ -v --asyncio-mode=auto --cov=src

# 只运行失败的测试
pytest tests/ -v -x
```

### 测试文件说明

#### tests/unit/
- `test_models.py` - 数据模型测试
  - 测试所有模型的创建和验证逻辑
  - 测试枚举类型和方法
  - 测试模型之间的关系

- `test_auth_api.py` - 认证API测试
  - 测试登录、注册、登出端点
  - 测试密码修改
  - 测试用户信息获取
  - 测试认证和授权逻辑

- `test_family_trees_api.py` - 族谱API测试
  - 测试族谱CRUD操作
  - 测试权限检查
  - 测试软删除
  - 测试分页和搜索
  - 测试数据验证

#### tests/integration/
- 待实现的集成测试
  - API端点集成测试
  - 数据库集成测试
  - 服务层集成测试

#### tests/e2e/
- 待实现的端到端测试
  - 用户注册和登录流程
  - 族谱创建和管理流程
  - 成员添加和关系管理流程
  - 加入请求和审批流程
  - 数据导出流程

## 测试覆盖率目标

| 层级 | 当前 | 目标 | 状态 |
|--------|------|------|------|
| Models | 5% | 80% | 🟡 进行中 |
| Services | 10% | 75% | 🟡 进行中 |
| API | 15% | 70% | 🟡 进行中 |
| Overall | 10% | 70% | 🟡 进行中 |

## 测试最佳实践

### 编写测试时
1. **遵循AAA模式** (Arrange-Act-Assert)
2. **使用有意义的测试名称**
3. **每个测试只测试一个功能**
4. **使用fixtures避免重复代码**
5. **保持测试简单和独立**

### 测试数据
1. **使用mock数据而非真实数据**
2. **清理测试数据**
3. **使用确定性数据便于调试**
4. **覆盖边界情况**

### 异步测试
1. **使用pytest-asyncio处理异步代码**
2. **正确设置asyncio模式**
3. **等待异步操作完成**

### 数据库测试
1. **使用测试数据库，不影响生产数据**
2. **事务回滚保持测试独立性**
3. **使用fixture管理测试数据生命周期**

## CI/CD集成

测试会在CI/CD流水线中自动运行：

```yaml
# .gitlab-ci.yml 中的测试配置
test:
  stage: test
  script:
    - cd backend
    - pip install -r requirements.txt
    - python3 -m pytest tests/ --cov=src
  coverage: '/Coverage'
  artifacts:
    reports:
      coverage_report:
        path: htmlcov/
```

## 故障排查

### 测试无法运行
1. 检查pytest版本是否兼容
2. 确保所有依赖已安装
3. 检查Python版本 >= 3.11

### 数据库连接错误
1. 确保测试数据库URL配置正确
2. 检查PostgreSQL服务是否运行
3. 验证数据库用户权限

### 覆盖率报告未生成
1. 检查pytest-cov是否安装
2. 确保pytest.ini中配置正确
3. 手动运行时添加--cov参数

## 质量门禁

测试必须满足以下质量门禁才能合并：

### 1. 单元测试覆盖率
- **最低要求**: 70%
- **计算方式**: `lines covered / total lines`

### 2. 集成测试覆盖率
- **最低要求**: 40%
- **计算方式**: `lines covered / total lines`

### 3. E2E测试通过率
- **最低要求**: 95%
- **计算方式**: `passed tests / total tests`

### 4. 性能要求
- **P95响应时间**: <= 500ms
- **计算方式**: 测量95%分位数的响应时间

### 5. 安全漏洞
- **高危漏洞数**: 0
- **检查内容**: OWASP Top 10常见漏洞

## 测试环境配置

### 开发环境
使用本地PostgreSQL或Docker容器中的数据库：
```bash
docker-compose up -d postgres
```

### 环境变量
测试需要配置以下环境变量：
```bash
# .env.test
DATABASE_URL=postgresql+asyncpg://familytree:testpassword@localhost:5432/familytree_test
TEST_MODE=true
```

## 有用的pytest命令

```bash
# 查看详细输出
pytest tests/unit/ -vv

# 只运行标记的测试
pytest tests/unit/ -m "not slow"

# 并行运行测试
pytest tests/ -n auto

# 停止在第一次失败
pytest tests/unit/ -x

# 显示打印输出
pytest tests/unit/ -s

# 显示最慢的10个测试
pytest tests/unit/ --duration=10
```

## 资源链接

- [pytest文档](https://docs.pytest.org/)
- [pytest-asyncio文档](https://pytest-asyncio.readthedocs.io/)
- [pytest-cov文档](https://pytest-cov.readthedocs.io/)
- [FastAPI测试文档](https://fastapi.tiangolo.com/tutorial/testing/)

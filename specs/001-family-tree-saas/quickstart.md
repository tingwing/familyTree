# 快速开始指南：多家族族谱 SaaS 平台

**日期**: 2026-04-10 | **阶段**: Phase 1 - 开发环境设置

## 前置要求

### 必需软件
- **Python 3.11+**: 后端开发
- **Node.js 18+**: 前端开发
- **Docker & Docker Compose**: 容器化部署
- **Git**: 版本控制
- **PostgreSQL Client**: 数据库管理工具（可选，推荐 pgAdmin 或 DBeaver）
- **VS Code** 或其他 IDE: 代码编辑器（推荐 VS Code + Python/TypeScript 扩展）

### 可选软件
- **Postman** 或 **Insomnia**: API 测试工具
- **pgAdmin 4** 或 **DBeaver**: PostgreSQL 图形化管理工具
- **Redis Commander**: Redis 图形化管理工具

## 项目克隆

```bash
# 克隆仓库
git clone <repository-url>
cd familyTree

# 切换到功能分支
git checkout 001-family-tree-saas
```

## 后端设置

### 1. 创建 Python 虚拟环境

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（使用 venv）
python3.11 -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 2. 安装依赖

```bash
# 安装 Python 依赖
pip install --upgrade pip
pip install -r requirements.txt

# 或使用 pip-tools（推荐）
pip install pip-tools
pip-compile requirements.in
pip install -r requirements.txt
```

### 3. 环境变量配置

创建 `.env` 文件：

```bash
# .env
# 数据库配置
DATABASE_URL=postgresql://familytree:familytree_pass@localhost:5432/familytree

# Redis 配置
REDIS_URL=redis://localhost:6379/0

# JWT 配置
JWT_SECRET_KEY=your-secret-key-change-in-production-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

# 应用配置
APP_NAME=多家族族谱 SaaS 平台
APP_VERSION=0.1.0
DEBUG=true
LOG_LEVEL=DEBUG

# 文件上传配置
MAX_UPLOAD_SIZE=10485760  # 10MB
UPLOAD_DIR=./uploads

# CORS 配置（开发环境）
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### 4. 数据库初始化

```bash
# 运行数据库迁移
alembic upgrade head

# 或使用脚本
python scripts/init_db.py
```

### 5. 运行后端服务

```bash
# 开发模式（自动重载）
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# 或使用脚本
python scripts/run_dev.py
```

验证后端服务：
```bash
# 检查健康状态
curl http://localhost:8000/health

# 访问 API 文档
open http://localhost:8000/docs  # Swagger UI
open http://localhost:8000/redoc  # ReDoc
```

## 前端设置

### 1. 安装依赖

```bash
# 进入前端目录
cd frontend

# 安装 Node.js 依赖
npm install
# 或使用 yarn
yarn install
```

### 2. 环境变量配置

创建 `.env` 文件：

```bash
# .env
# API 配置
VITE_API_BASE_URL=http://localhost:8000/api/v1

# 应用配置
VITE_APP_NAME=多家族族谱 SaaS 平台
VITE_APP_VERSION=0.1.0
```

### 3. 运行前端服务

```bash
# 开发模式（Vite）
npm run dev

# 或使用 yarn
yarn dev
```

验证前端服务：
```bash
# 访问前端应用
open http://localhost:5173
```

## Docker 设置（推荐）

### 1. 使用 Docker Compose 启动所有服务

```bash
# 在项目根目录
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 2. Docker Compose 服务

- `backend`: 后端 API 服务（端口 8000）
- `frontend`: 前端应用（端口 3000）
- `db`: PostgreSQL 数据库（端口 5432）
- `redis`: Redis 缓存（端口 6379）
- `pgadmin`: PostgreSQL 图形化管理工具（端口 5050）

### 3. 初始化数据库

```bash
# 进入后端容器
docker-compose exec backend bash

# 运行数据库迁移
alembic upgrade head

# 创建测试用户
python scripts/create_test_user.py
```

## 数据库管理

### 使用 pgAdmin

1. 访问 http://localhost:5050
2. 登录（默认：admin@admin.com / admin）
3. 添加服务器：
   - Host: `db`
   - Port: `5432`
   - Username: `familytree`
   - Password: `familytree_pass`

### 使用 psql 命令行

```bash
# 进入 PostgreSQL 容器
docker-compose exec db psql -U familytree -d familytree

# 查看所有表
\dt

# 查看表结构
\d users
\d family_trees

# 退出 psql
\q
```

### 使用 DBeaver（推荐）

1. 下载安装 DBeaver
2. 创建新连接：
   - Driver: PostgreSQL
   - Host: `localhost`
   - Port: `5432`
   - Database: `familytree`
   - Username: `familytree`
   - Password: `familytree_pass`

## 测试

### 后端测试

```bash
# 进入后端目录
cd backend

# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit

# 运行集成测试
pytest tests/integration

# 运行特定测试文件
pytest tests/unit/test_models.py

# 生成覆盖率报告
pytest --cov=src --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

### 前端测试

```bash
# 进入前端目录
cd frontend

# 运行所有测试
npm test

# 运行单元测试
npm run test:unit

# 运行 E2E 测试（需要先启动服务）
npm run test:e2e

# 生成覆盖率报告
npm run test:coverage
```

## 常用命令

### 后端

```bash
# 代码格式化
black src/
isort src/

# 代码检查
flake8 src/
mypy src/

# 运行数据库迁移
alembic upgrade head

# 创建新迁移
alembic revision --autogenerate -m "描述"

# 回滚迁移
alembic downgrade -1
```

### 前端

```bash
# 代码格式化
npm run format

# 代码检查
npm run lint

# 类型检查
npm run type-check

# 构建生产版本
npm run build

# 预览生产构建
npm run preview
```

## 开发工作流

### 1. 创建功能分支

```bash
# 从 001-family-tree-saas 分支创建功能分支
git checkout -b feature/user-authentication
```

### 2. 开发功能

```bash
# 后端开发
cd backend
# 修改代码、编写测试

# 前端开发
cd frontend
# 修改代码、编写测试
```

### 3. 本地测试

```bash
# 运行测试
# 后端
cd backend && pytest

# 前端
cd frontend && npm test

# 集成测试
docker-compose up -d
# 手动测试功能
```

### 4. 提交代码

```bash
# 查看变更
git status
git diff

# 添加文件
git add .

# 提交
git commit -m "feat: 实现用户认证功能"

# 推送到远程
git push origin feature/user-authentication
```

### 5. 创建 Pull Request

```bash
# 创建 Pull Request 到 001-family-tree-saas 分支
# 等待代码审查
# 合并后删除功能分支
git checkout 001-family-tree-saas
git branch -d feature/user-authentication
```

## 故障排查

### 问题：数据库连接失败

**原因**: PostgreSQL 容器未启动或配置错误

**解决方案**:
```bash
# 检查 PostgreSQL 容器状态
docker-compose ps db

# 查看容器日志
docker-compose logs db

# 重启容器
docker-compose restart db
```

### 问题：后端 API 无法访问

**原因**: 后端服务未启动或端口被占用

**解决方案**:
```bash
# 检查端口占用
lsof -i :8000

# 停止占用进程
kill -9 <PID>

# 重启后端服务
docker-compose restart backend
```

### 问题：前端无法连接后端 API

**原因**: CORS 配置错误或 API URL 不正确

**解决方案**:
1. 检查后端 CORS 配置（`.env` 文件中的 `CORS_ORIGINS`）
2. 检查前端 API URL 配置（`frontend/.env` 文件中的 `VITE_API_BASE_URL`）
3. 确保后端和前端服务都正在运行

### 问题：数据库迁移失败

**原因**: 迁移文件冲突或数据库状态不一致

**解决方案**:
```bash
# 查看迁移状态
alembic current

# 标记迁移为完成（谨慎使用）
alembic stamp head

# 回滚并重新运行
alembic downgrade base
alembic upgrade head
```

## 下一步

1. ✅ 开发环境设置完成
2. ⏭️ 阅读 `contracts/api-endpoints.md` 了解 API 接口
3. ⏭️ 阅读 `contracts/database-schema.md` 了解数据库结构
4. ⏭️ 开始第一个功能开发（参考 `tasks.md`）
5. ⏭️ 查看 `docs/api.md` 了解 API 使用示例

## 资源链接

- **FastAPI 文档**: https://fastapi.tiangolo.com/
- **React 文档**: https://react.dev/
- **TypeScript 文档**: https://www.typescriptlang.org/docs/
- **PostgreSQL 文档**: https://www.postgresql.org/docs/
- **SQLAlchemy 文档**: https://docs.sqlalchemy.org/
- **Vite 文档**: https://vitejs.dev/
- **Ant Design 文档**: https://ant.design/
- **ECharts 文档**: https://echarts.apache.org/

## 团队协作

### 代码审查
- 所有代码必须经过至少一人审查
- 审查重点：代码质量、测试覆盖率、符合宪法原则
- 审查通过后才能合并到主分支

### Git 提交规范
使用 Conventional Commits 规范：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具相关

示例：
```bash
git commit -m "feat: 实现用户注册功能"
git commit -m "fix: 修复关系验证逻辑错误"
git commit -m "docs: 更新 API 文档"
```

### 问题报告
使用 GitHub Issues 跟踪 bug 和功能请求：
- Bug 报告模板：描述、复现步骤、预期行为、实际行为
- 功能请求模板：功能描述、使用场景、预期收益

---

**祝开发愉快！** 🚀

如有问题，请联系团队负责人或在项目中提 Issue。

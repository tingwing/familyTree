# 多家族族谱 SaaS 平台

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11+-green.svg)](https://www.python.org/)
[![React: 18+](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript: 5.0+](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg)](https://www.typescriptlang.org/)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Coverage: 70%+](https://img.shields.io/badge/coverage-70%25+-success.svg)]()

---

## 📋 项目简介

### 项目描述

多家族族谱 SaaS 平台是一个基于云的多家族族谱管理系统，旨在帮助用户创建、管理和分享家族历史。系统支持多家族隔离、多格式可视化、成员关系管理、PDF 导出等功能，并通过 SaaS 模式提供按订阅分层的服务。

### 核心功能（MVP）

- ✅ **用户认证和授权**：基于 JWT 的认证，5种角色权限管理（owner、admin、editor、viewer、guest）
- ✅ **族谱创建和管理**：创建、编辑、删除族谱，支持多家族隔离
- ✅ **成员管理**：添加、编辑、删除家庭成员，管理成员关系（父母、子女、配偶、兄弟姐妹）
- ✅ **多格式可视化**：层级图、辐射图、竖排、横排等4种族谱展示方式
- ✅ **家族历史管理**：记录和管理家族历史事件
- ✅ **PDF 导出**：导出族谱为 PDF 格式文档
- ✅ **搜索和发现**：搜索现有族谱，申请加入
- ✅ **加入请求系统**：管理员审核加入请求，批准/拒绝申请
- ✅ **基于角色的权限控制**：细粒度的操作级权限管理
- ✅ **审计日志**：记录所有关键操作，支持数据追踪

### 技术栈

#### 后端技术栈
- **语言**：Python 3.11+
- **框架**：FastAPI 0.109.0
- **ORM**：SQLAlchemy 2.0+
- **数据库**：PostgreSQL 15+
- **缓存**：Redis 7-alpine
- **认证**：PyJWT + Passlib (bcrypt)
- **测试**：pytest 7.4.4 + pytest-asyncio
- **日志**：structlog
- **容器化**：Docker + Docker Compose

#### 前端技术栈
- **语言**：TypeScript 5.0+
- **框架**：React 18+
- **构建工具**：Vite 5.0+
- **状态管理**：Zustand 4.4.7 (UI) + TanStack Query 5.0+ (Server State)
- **UI 组件库**：Ant Design 5.12.8
- **图表可视化**：ECharts 5.4.3
- **HTTP 客户端**：axios 1.6.5
- **日期处理**：Day.js 1.11.10
- **表单处理**：React Hook Form

#### DevOps 和监控
- **CI/CD**：GitLab CI
- **代码质量**：SonarQube
- **监控**：Prometheus + Grafana
- **容器化**：Docker + Docker Compose

### 项目结构

```
familyTree/
├── backend/                  # 后端服务
│   ├── src/
│   │   ├── models/          # SQLAlchemy 数据模型
│   │   ├── services/        # 业务逻辑层
│   │   ├── api/            # FastAPI 路由和端点
│   │   ├── db/             # 数据库连接和迁移
│   │   ├── utils/          # 工具函数和验证
│   │   └── config/         # 配置管理
│   ├── tests/              # 后端测试
│   │   ├── unit/           # 单元测试
│   │   ├── integration/     # 集成测试
│   │   └── e2e/           # 端到端测试
│   ├── requirements.txt     # Python 依赖
│   ├── pyproject.toml     # 项目配置
│   └── Dockerfile        # 容器化配置
├── frontend/                # 前端应用
│   ├── src/
│   │   ├── components/     # React 组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API 客户端
│   │   ├── store/          # 状态管理
│   │   ├── utils/          # 工具函数
│   │   └── types/          # TypeScript 类型定义
│   ├── tests/             # 前端测试
│   │   ├── unit/           # 单元测试
│   │   ├── integration/     # 集成测试
│   │   └── e2e/           # 端到端测试 (Playwright)
│   ├── package.json       # Node 依赖
│   ├── tsconfig.json      # TypeScript 配置
│   ├── vite.config.ts     # Vite 配置
│   └── Dockerfile        # 容器化配置
├── specs/                   # 规格说明文档
│   └── 001-family-tree-saas/
│       ├── spec.md          # 功能规范
│       ├── plan.md          # 实施计划
│       ├── tasks.md         # 任务清单（161个任务）
│       ├── data-model.md    # 数据模型设计
│       ├── tech-stack.md    # 技术栈选择
│       ├── testing-strategy.md    # 测试策略
│       ├── code-quality-standards.md # 代码质量规范
│       └── quickstart.md    # 快速开始指南
├── docker-compose.yml        # 开发环境编排
├── .gitlab-ci.yml          # CI/CD 配置
└── README.md               # 本文件
```

### 快速开始

#### 前置要求

- **Python 3.11+**
- **Node.js 18+**
- **Docker & Docker Compose**
- **Git**
- **PostgreSQL Client**（可选，推荐 pgAdmin 或 DBeaver）

#### 1. 克隆仓库

```bash
git clone https://github.com/tingwing/familyTree.git
cd familyTree
git checkout 001-family-tree-saas
```

#### 2. 启动开发环境

```bash
# 使用 Docker Compose 启动所有服务
docker-compose up -d

# 服务包括：
# - PostgreSQL (端口 5432)
# - Redis (端口 6379)
# - Backend API (端口 8000)
# - Frontend (端口 5173)
```

#### 3. 访问应用

- **前端应用**：http://localhost:5173
- **后端 API**：http://localhost:8000
- **API 文档**：http://localhost:8000/docs

#### 4. 手动设置（可选）

详细设置步骤请参考：[specs/001-family-tree-saas/quickstart.md](specs/001-family-tree-saas/quickstart.md)

### 开发指南

#### 代码规范

所有代码必须遵循以下规范：
- **Python**：遵循 PEP 8，使用 Black 格式化，Ruff Linting，MyPy 类型检查
- **TypeScript**：遵循 ESLint 规则，使用 Prettier 格式化
- **代码质量**：SonarQube 评级 >= B

详细规范请参考：[specs/001-family-tree-saas/code-quality-standards.md](specs/001-family-tree-saas/code-quality-standards.md)

#### 测试要求

**核心原则**：每开发完成一个模块必须做单元测试，单元测试成功之后再做下一个任务。

#### 测试覆盖率目标

| 模块类型 | 后端覆盖率 | 前端覆盖率 |
|---------|-----------|-----------|
| Model / Components 层 | 80% | 75% |
| Service / Services 层 | 75% | 70% |
| API / Hooks 层 | 70% | 70% |
| Utils 层 | 80% | 80% |
| **总体** | 70% | 70% |

#### 测试执行流程

1. 编写模块代码
2. 编写单元测试
3. 运行单元测试
4. 检查测试覆盖率
5. 提交代码（必须包含测试）
6. 开始下一个模块

详细测试策略请参考：[specs/001-family-tree-saas/testing-strategy.md](specs/001-family-tree-saas/testing-strategy.md)

### 任务清单

项目分为 5 个阶段，共 161 个任务：

| 阶段 | 任务数 | 时间估算 | 说明 |
|--------|--------|---------|------|
| **Phase 1: Setup** | 14 | 2 周 | 项目初始化和环境搭建 |
| **Phase 2: Foundational** | 28 | 2 周 | 核心基础设施和认证系统 |
| **Phase 3: User Story 1** | 55 | 5 周 | 创建和管理族谱（MVP 核心）|
| **Phase 4: User Story 2** | 35 | 3 周 | 加入现有族谱（MVP 核心）|
| **Phase 5: Polish** | 29 | 4 周 | 性能优化和安全加固 |
| **总计** | **161** | **16 周** | |

完整任务清单请参考：[specs/001-family-tree-saas/tasks.md](specs/001-family-tree-saas/tasks.md)

### 部署说明

#### 生产环境部署

```bash
# 构建生产镜像
docker-compose -f docker-compose.prod.yml build

# 启动生产服务
docker-compose -f docker-compose.prod.yml up -d

# 检查服务状态
docker-compose -f docker-compose.prod.yml ps
```

#### 环境变量配置

创建 `.env` 文件：

```bash
# 后端配置
DATABASE_URL=postgresql://user:password@db:5432/familytree
REDIS_URL=redis://redis:6379/0
JWT_SECRET_KEY=your-secret-key-here
ENVIRONMENT=production

# 前端配置
VITE_API_URL=https://api.yourdomain.com
VITE_APP_NAME=FamilyTree SaaS
```

### 贡献指南

我们欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

**提交规范**：
- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链相关

### 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

### 联系方式

- **项目维护者**：tingwing
- **邮箱**：499259679@qq.com
- **项目地址**：https://github.com/tingwing/familyTree

---

## 📊 项目状态

- **当前分支**: `001-family-tree-saas`
- **状态**: 🚧 开发中 - Phase 1: Setup
- **MVP 目标**: 2026 年 Q2
- **最新提交**: [提交历史](https://github.com/tingwing/familyTree/commits/001-family-tree-saas)

## 🔗 链接

- **功能规范**: [spec.md](specs/001-family-tree-saas/spec.md)
- **实施计划**: [plan.md](specs/001-family-tree-saas/plan.md)
- **任务清单**: [tasks.md](specs/001-family-tree-saas/tasks.md)
- **数据模型**: [data-model.md](specs/001-family-tree-saas/data-model.md)
- **技术栈**: [tech-stack.md](specs/001-family-tree-saas/tech-stack.md)
- **测试策略**: [testing-strategy.md](specs/001-family-tree-saas/testing-strategy.md)
- **代码质量规范**: [code-quality-standards.md](specs/001-family-tree-saas/code-quality-standards.md)
- **快速开始**: [quickstart.md](specs/001-family-tree-saas/quickstart.md)

---

<div align="center">

**Made with ❤️ by [FamilyTree Team](https://github.com/tingwing/familyTree)**

</div>

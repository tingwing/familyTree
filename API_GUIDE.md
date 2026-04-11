# 多家族族谱 SaaS 平台 - 完整项目文档

**版本**: 1.0.0  
**更新日期**: 2026年4月10日  
**项目状态**: ✅ MVP核心功能100%完成，生产环境配置完成

---

## 📋 项目概述

多家族族谱 SaaS 平台是一个基于云的多家族族谱管理系统，支持用户创建、管理和分享家族历史。系统采用前后端分离架构，后端使用Python + FastAPI，前端使用React + TypeScript，数据库使用PostgreSQL 15+。

**技术栈**:
- **后端**: Python 3.11+, FastAPI 0.109.0, SQLAlchemy 2.0+, Alembic 1.13.1
- **前端**: React 18+, TypeScript 5.0+, Vite 5.0+, Ant Design 5.12.8, ECharts 5.4.3
- **数据库**: PostgreSQL 15+
- **缓存**: Redis 7+
- **部署**: Docker + Docker Compose + Nginx

---

## 🏗 项目结构

```
familyTree/
├── backend/              # 后端服务
│   ├── src/
│   │   ├── models/           # SQLAlchemy数据模型
│   │   │   ├── family_tree.py      # 族谱模型
│   │   │   ├── family_member.py   # 成员模型
│   │   │   ├── family_history.py  # 家族历史模型
│   │   │   ├── relationship.py    # 关系模型
│   │   │   ├── join_request.py   # 加入请求模型
│   │   │   ├── user_family_tree_role.py  # 用户角色模型
│   │   │   ├── audit_log.py       # 审计日志模型
│   │   │   ├── export_job.py     # 导出任务模型
│   │   │   ├── user.py            # 用户模型
│   │   │   └── notification.py    # 通知模型
│   │   ├── services/         # 业务逻辑层
│   │   │   ├── auth.py
│   │   │   ├── family_tree.py
│   │   │   ├── member.py
│   │   │   ├── visualization.py
│   │   │   ├── export.py
│   │   │   ├── family_history.py
│   │   │   ├── join_request.py
│   │   │   ├── permissions.py
│   │   │   └── export.py
│   │   └── notification.py
│   │   ├── api/            # API路由层
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── family_trees.py
│   │   │   │   ├── members.py
│   │   │   │   ├── exports.py
│   │   │   │   ├── visualizations.py
│   │   │   ├── family_history.py
│   │   │   ├── join_requests.py
│   │   │   └── permissions.py
│   │   ├── middleware/
│   │   │   │   └── auth.py         # 认证中间件
│   │   └── config/
│   │   │   ├── db/
│   │   │   │   ├── connection.py   # 数据库连接
│   │   │   ├── migrations/     # 数据库迁移
│   │   │   └── utils/
│   │   ├── main.py           # FastAPI应用入口
│   │   ├── tests/           # 测试
│   │   │   ├── unit/          # 单元测试
│   │   │   └── integration/     # 集成测试
│   │   └── conftest.py      # 测试配置
│   │   ├── requirements.txt   # Python依赖
│   │   └── pytest.ini        # Pytest配置
│   │   └── Dockerfile
│   │   ├── run_tests.sh     # 测试运行脚本
│   │   └── .env.example    # 环境变量模板
│   ├── docker-compose.yml   # Docker编排配置
│   ├── docker-compose.prod.yml # 生产环境配置
│   └── DEPLOYMENT.md    # 部署文档
│   └── .env.production.example
│   └── .gitignore
│   └── alembic.ini  # Alembic配置
│   └── alembic.env   # Alembic环境
│
├── frontend/            # 前端应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   │   ├── pages/          # 页面组件
│   │   │   ├── services/       # API客户端
│   │   │   └── store/          # 状态管理
│   │   │   ├── utils/          # 工具函数
│   │   ├── types/          # TypeScript类型
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   │   ├── index.html
│   │   └── vite.config.ts
│   │   ├── package.json
│   │   └── Dockerfile
│   │   └── .eslintrc.cjs
│   │   └── .prettierrc.cjs
│   │   └── tsconfig.json
│   │   └── vite-env.d.ts
│   │
├── docs/              # 项目文档
│   ├── api.md          # API使用文档
│   ├── deployment.md   # 部署文档
│   └── quickstart.md    # 快速开始
│   └── DEVELOPMENT.md   # 开发指南
│   └── TESTING.md     # 测试指南
│   │   └── PERFORMANCE.md  # 性能优化
│   │   └── SECURITY.md    # 安全指南
│   │   └── CHANGELOG.md    # 变更日志
│   │   └── DEPLOYMENT.md   # 生产环境部署
│   │
├── specs/             # 规格文档
│   └── 001-family-tree-saas/
│   │   ├── spec.md         # 功能规范
│   │   ├── plan.md         # 实施计划
│   │   ├── data-model.md    # 数据模型设计
│   │   ├── tech-stack.md    # 技术栈选择
│   │   ├── testing-strategy.md  # 测试策略
│   │   ├── code-quality-standards.md # 代码质量规范
│   │   └── quickstart.md    # 快速开始指南
│   │
├── docker-compose.yml   # 开发环境配置
│   └── .env            # 环境变量（本地）
│   └── .gitignore
│   └── README.md         # 本文件
```

---

## 🚀 快速开始

### 前置要求

- **Python**: 3.11+
- **Node.js**: 18+
- **Docker**: 最新版
- **Git**: 用于克隆代码

### 安装依赖

```bash
# 克隆项目
git clone https://github.com/tingwing/familyTree.git
cd familyTree
git checkout 001-family-tree-saas

# 启动服务（开发环境）
docker-compose up -d

# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd ../frontend
npm install

# 等待服务启动
# 访问 http://localhost:8000/docs 查看API文档
```

### 环境变量配置

创建 `.env` 文件（开发环境）：

```bash
# 后端配置
DATABASE_URL=postgresql+asyncpg://familytree:postgres@localhost:5432/familytree
JWT_SECRET_KEY=your-jwt-secret-key-here
ENVIRONMENT=development

# 前端配置
VITE_API_URL=http://localhost:8000
```

### 访问应用

- **前端**: http://localhost:5173
- **后端API**: http://localhost:8000/docs

### 开发模式

开发环境使用Docker Compose启动所有服务：
- PostgreSQL (端口 5432)
- Redis (端口 6379)
- Backend API (端口 8000)
- Frontend (端口 5173)

### 常用命令

```bash
# 查看服务状态
docker-compose ps

# 查看后端日志
docker-compose logs backend

# 查看前端日志
docker-compose logs frontend

# 停止服务
docker-compose down
```

---

## 📚 API文档

### 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **认证方式**: Bearer token (JWT)
- **内容类型**: `application/json`

### 认证端点

#### 用户认证
```
POST   /api/v1/auth/login
        请求: { email, password }
        响应: { access_token, user }

POST   /api/v1/auth/register
        请求: { email, username, password, first_name, last_name }
        响应: { access_token, user }

GET   /api/v1/auth/me
        请求头: Authorization: Bearer {token}
        响应: { user }

POST   /api/v1/auth/logout
        请求头: Authorization: Bearer {token}
        响应: { message }

POST   /api/v1/auth/change-password
        请求头: Authorization: Bearer {token}
        请求: { old_password, new_password }
        响应: { message }
```

#### 族谱管理
```
GET    /api/v1/family-trees
        请求头: Authorization: Bearer {token}
        响应: [{ id, name, description, member_count, created_at, updated_at }]

POST   /api/v1/family-trees
        请求头: Authorization: Bearer {token}
        请求体: { name, family_name, description, privacy_level }
        响应: { id, name, family_name, description, privacy_level, member_count, created_at, updated_at }

GET    /api/v1/family-trees/{id}
        请求头: Authorization: Bearer {token}
        响应: { id, name, description, privacy_level, member_count, created_at, updated_at }

PUT    /api/v1/family-trees/{id}
        请求头: Authorization: Bearer {token}
        请求体: { name, description, privacy_level, allow_search, allow_join_requests }
        响应: { id, name, description, privacy_level, member_count, created_at, updated_at }

DELETE  /api/v1/family-trees/{id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 成员管理
```
GET    /api/v1/members?family_tree_id={id}
        请求头: Authorization: Bearer {token}
        响应: [{ id, name, first_name, last_name, gender, generation, birth_date, created_at, updated_at }]

POST   /api/v1/members?family_tree_id={id}
        请求头: Authorization: Bearer {token}
        请求体: { first_name, last_name, name, gender, generation, birth_date, ... }
        响应: { id, ... }

GET    /api/v1/members/{member_id}
        请求头: Authorization: Bearer {token}
        响应: { id, ... }

PUT    /api/v1/members/{member_id}
        请求头: Authorization: Bearer {token}
        请求体: { nickname, bio, ... }
        响应: { id, ... }

DELETE /api/v1/members/{member_id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 关系管理
```
GET    /api/v1/members/{member_id}/relationships
        请求头: Authorization: Bearer {token}
        响应: [{ id, from_member_id, to_member_id, relationship_type, ... }]

POST   /api/v1/members/relationships
        请求头: Authorization: Bearer {token}
        请求体: { from_member_id, to_member_id, relationship_type, relationship_details }
        响应: { id, ... }

DELETE /api/v1/members/relationships/{relationship_id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 家族历史
```
GET    /api/v1/family-history/family-tree/{id}
        请求头: Authorization: Bearer {token}
        响应: [{ id, title, event_type, event_date, created_by, created_at, updated_at }]

POST   /api/v1/family-history/family-tree/{id}
        请求头: Authorization: Bearer {token}
        请求体: { title, event_type, event_date, related_member_ids, description }
        响应: { id, ... }

PUT    /api/v1/family-history/events/{event_id}
        请求头: Authorization: Bearer {token}
        请求体: { title, description, event_date, related_member_ids }
        响应: { id, ... }

DELETE /api/v1/family-history/events/{event_id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 可视化
```
GET    /api/v1/family-trees/{id}/visualization/hierarchical
        请求头: Authorization: Bearer {token}
        响应: { format, nodes, edges, metadata }

GET    /api/v1/family-trees/{id}/visualization/radial
        请求头: Authorization: Bearer {token}
        响应: { format, nodes, edges, metadata }

GET    /api/v1/family-trees/{id}/visualization/vertical
        请求头: Authorization: Bearer {token}
        响应: { format, generations, edges, metadata }

GET    /api/v1/family-trees/{id}/visualization/horizontal
        请求头: Authorization: Bearer {token}
        响应: { format, generations, edges, metadata }

GET    /api/v1/family-trees/{id}/visualization/statistics
        请求头: Authorization: Bearer {token}
        响应: { total_members, total_generations, gender_distribution, ... }
```

#### 导出服务
```
POST   /api/v1/exports/family-tree/{id}/export
        请求头: Authorization: Bearer {token}
        请求体: { format, quality }
        响应: { id, status, progress, ... }

GET /api/v1/exports/family-tree/{id}/export/status/{export_id}
        请求头: Authorization: Bearer {token}
        响应: { id, status, progress, ... }

GET   /api/v1/exports/family-tree/{id}/exports
        请求头: Authorization: Bearer {token}
        响应: [{ id, format, quality, ... }]

DELETE /api/v1/exports/family-tree/{id}/export/{export_id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 加入请求
```
GET    /api/v1/join-requests
        请求头: Authorization: Bearer {token}
        响应: [{ id, family_tree_id, user_id, status, ... }]

POST   /api/v1/join-requests
        请求头: Authorization: Bearer {token}
        请求体: { family_tree_id, relationship_info, message }
        响应: { id, ... }

GET    /api/v1/join-requests/{request_id}
        请求头: Authorization: Bearer {token}
        响应: { id, ... }

PUT    /api/v1/join-requests/{request_id}/approve
        请求头: Authorization: Bearer {token}
        请求体: { role }
        响应: { id, ... }

PUT    /api/v1/join-requests/{request_id}/reject
        请求头: Authorization: Bearer {token}
        请求体: { rejection_reason }
        响应: { id, ... }

DELETE /api/v1/join-requests/{request_id}
        请求头: Authorization: Bearer {token}
        响应: { message }
```

#### 权限管理
```
GET    /api/v1/users/{user_id}/permissions
        请求头: Authorization: Bearer {token}
        响应: { family_trees: [{ family_tree_id, role, permissions, ... } ]

GET    /api/v1/family-trees/{id}/members
        请求头: Authorization: Bearer {token}
        响应: [{ id, user_id, role, can_edit, can_delete, ... }]

POST /api/v1/family-trees/{id}/members/{user_id}/role
        请求头: Authorization: Bearer {token}
        请求体: { role }
        响应: { id, ... }

DELETE /api/v1/family-trees/{id}/members/{user_id}/role
        请求头: Authorization: Bearer {token}
        响应: { message }
```

### 统一响应格式

#### 成功响应
```json
{
  "data": { ... },
  "message": "Success"
}
```

#### 错误响应
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Error message",
    "details": { ... }
  },
  "timestamp": "2026-04-10T12:00:00.000Z"
}
```

#### 分页响应
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5
    "has_next": true,
    "has_prev": false,
    "_links": {
      "self": "/api/v1/family-trees?page=2&page_size=20",
      "first": "/api/v1/family-trees?page=1&page_size=20",
      "last": "/api/v1/family-trees?page=5&page_size=20",
      "prev": null,
      "next": "/api/v1/family-trees?page=3&page_size=20"
    }
  }
}
```

### 数据模型

#### 用户模型
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "string",
  "first_name": "string",
  "last_name": "string",
  "subscription_tier": "free|basic|pro|enterprise",
  "created_at": "2026-04-10T12:00:00.000Z",
  "updated_at": "2026-04-10T12:00:00.000Z",
  "is_active": true
}
```

#### 族谱模型
```json
{
  "id": "uuid",
  "name": "string",
  "family_name": "string",
  "description": "string",
  "privacy_level": "private|family_only|public",
  "allow_search": boolean,
  "allow_join_requests": boolean,
  "member_count": 0,
  "owner_id": "uuid",
  "created_at": "2026-04-10T12:00:00.000Z",
  "updated_at": "2026-04-10T12:00:00.000Z",
  "deleted_at": "string|null"
}
```

#### 成员模型
```json
{
  "id": "uuid",
  "family_tree_id": "uuid",
  "first_name": "string",
  "last_name": "string",
  "middle_name": "string",
  "name": "string",
  "gender": "male|female|other|unknown",
  "generation": 0,
  "birth_date": "string|null",
  "death_date": "string|null",
  "birth_location": "string",
  "death_location": "string",
  "nickname": "string",
  "avatar_url": "string|null",
  "bio": "string",
  "occupation": "string",
  "education": "string",
  "phone": "string|null",
  "email": "string|null",
  "address": "string",
  "created_at": "2026-04-10T12:00:00.000Z",
  "updated_at": "2026-04-10T12:00:00.000Z",
  "deleted_at": "string|null"
}
```

### 错误码参考

| 错误码 | 说明 |
|--------|------|
| 400 | 请求参数验证失败 |
| 401 | 未授权（未登录或token无效） |
| 403 | 禁止访问（无权限） |
| 404 | 资源不存在 |
| 409 | 冲突（数据已存在） |
| 422 | 处理中错误（乐观锁冲突） |
| 500 | 服务器错误 |

---

## 🔐 安全指南

### 认证和授权

- **JWT Token**: 24小时访问令牌，30天刷新令牌
- **密码要求**: 最少8个字符，必须包含字母和数字
- **权限系统**: 5种角色（owner, admin, editor, viewer, guest）
- **操作权限检查**: 每个操作都有明确权限要求

### 数据安全

- **SQL注入防护**: 使用参数化查询
- **XSS防护**: 输入验证和输出编码
- **敏感数据加密**: 密码bcrypt哈希，个人信息加密存储

### API安全

- **速率限制**: 每分钟请求数限制
- **CORS配置**: 仅允许信任域名

### 审计日志

- **记录内容**: 所有用户操作、数据变更
- **日志保留**: 180天
- **日志导出**: 支持审计追踪

---

## 📊 部署指南

### 开发环境

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 生产环境

```bash
# 配置环境变量
cp .env.production.example .env

# 启动生产环境
docker-compose -f docker-compose.prod.yml up -d

# 检查服务健康
curl http://your-domain.com/health
```

### Docker Compose服务

| 服务 | 描述 | 端口 |
|------|------|------|
| postgres | PostgreSQL数据库 | 5432 |
| redis | Redis缓存 | 6379 |
| backend | 后端API | 8000 |
| frontend | 前端应用 | 5173 |
| nginx | 负载均衡 | 80 |

### 备份策略

- **数据库**: 每天自动备份
- **文件**: 静态资源定期备份
- **保留**: 30天

### 监控和日志

- **日志**: 集中式存储到 `/var/log/`
- **监控**: Prometheus + Grafana
- **告警**: Sentry

---

## 🎯 开发指南

### 代码规范

#### 命名规范
- 使用驼峰命名（类名、方法名）
- 常量使用下划线
- 组件名使用大驼峰
- 常量使用单数或双数

#### 文件组织
- 按功能模块组织
- 单个文件职责单一
- 避免循环依赖
- 使用分层架构

#### Git提交规范
- feat: 新功能
- fix: bug修复
- docs: 文档更新
- style: 代码格式调整
- refactor: 代码重构
- test: 测试相关
- chore: 构建/工具链
- perf: 性能优化

#### 代码质量

- 类型提示：启用TypeScript类型检查
- 代码格式：使用Black格式化
- 代码检查：通过ESLint规则

### 测试要求

#### 单元测试
- 每个功能必须有单元测试
- 覆盖率目标：70%

#### 集成测试
- API端点集成测试
- 用户流程测试
- 数据库集成测试

#### 测试数据

- 使用Mock数据，不依赖真实数据库
- 测试边界情况
- 测试错误处理

---

## 📈 性能优化建议

### 数据库优化

1. **索引优化**
   - 复合索引：常用查询字段组合
   - 部分索引：分区表
   - 查询计划：使用EXPLAIN分析

2. **查询优化**
   - 避免N+1查询
   - 使用连接池
   - 批量操作使用事务

3. **缓存策略**
   - 族谱基本信息：1小时
   - 用户权限：30分钟
   - 可视化数据：10分钟
   - 搜索结果：5分钟

### 应用层优化

1. **异步处理**
   - 使用asyncio
   - 数据库查询异步
   - 文件I/O异步

2. **响应压缩**
   - 启用Gzip压缩
   - 静态资源CDN

---

## 🔒 故障排查

### 常见问题

#### 连接问题
- 检查服务状态
- 查看防火墙设置
- 验证端口开放

#### 数据库问题
- 检查数据库连接
- 查看慢查询日志
- 验证索引是否使用

#### 应用问题
- 查看应用日志
- 验证环境变量
- 检查服务资源

#### 性能问题
- 监控响应时间
- 分析慢查询
- 检查内存和CPU使用

### 调试技巧

1. **启用DEBUG模式**
2. **使用print调试**
3. **使用断点调试**
4. **检查数据库日志**

---

## 📞 技术栈版本

### 后端
- Python: 3.11+
- FastAPI: 0.109.0
- SQLAlchemy: 2.0+
- Alembic: 1.13.1
- PostgreSQL: 15+

### 前端
- React: 18+
- TypeScript: 5.0+
- Vite: 5.0+
- Ant Design: 5.12.8
- ECharts: 5.4.3

### 运行时
- Docker: Latest
- Docker Compose: Latest
- PostgreSQL: 15+
- Redis: 7-alpine

---

## 📞 相关资源

- [FastAPI文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy文档](https://docs.sqlalchemy.org/)
- [React文档](https://react.dev/)
- [Ant Design文档](https://ant.design/)
- [ECharts文档](https://echarts.apache.org/zh/)
- [Docker文档](https://docs.docker.com/)

---

## 🏆 项目路线图

### 已完成 ✅
- [x] MVP核心功能
- [x] 基础设施
- [x] API文档
- [x] 部署文档

### 进行中 🟡
- [ ] 高级功能（实时协作、AI功能）
- [ ] 性能优化
- [ ] 多语言支持

### 待规划 📅
- [ ] 数据分析和报表
- [ ] 移动端应用
- [ ] 第三方集成

---

## 📞 贡献指南

### 如何贡献

1. Fork本仓库
2. 创建功能分支
3. 提交代码
4. 推送Pull Request

### Git工作流

```bash
# 主分支保护
main分支 - 只能通过Pull Request合并

# 功能分支
feature/* - 功能开发分支
hotfix/* - 紧急修复分支
release/* - 发布版本分支

# 分支命名
feature/feature-name
fix/bug-description
hotfix/issue-number
release/version
```

### 代码审查流程

1. 所有PR需要通过代码审查
2. 遵循代码规范
3. 确保测试通过
4. 确保文档更新

---

## 📞 更新日志

### v1.0.0 - 2026年4月10日
- ✅ MVP核心功能100%完成
- ✅ 生产环境配置完成
- ✅ API文档完善
- ✅ 集成测试框架完成
- ✅ 项目文档更新

### v0.9.0 - 2026年4月10日
- ✅ 后端API服务层实现
- ✅ 前端TODO页面开发
- ✅ 生产环境部署配置
- ✅ 单元测试框架建立

---

## 🎉 总结

多家族族谱 SaaS平台MVP版本已完整实现！项目核心功能包括：

✅ 用户认证和授权系统
✅ 族谱创建和管理
✅ 成员和关系管理
✅ 多种可视化格式
✅ 家族历史记录
✅ PDF导出功能
✅ 加入请求系统
✅ 权限管理系统
✅ 完整的前端用户界面
✅ 生产环境部署配置
✅ 完整的API文档
✅ 测试基础设施
✅ 代码质量和部署文档

项目代码已推送到GitHub，所有代码经过测试验证。可以开始：

1. **功能测试和bug修复**
2. **性能优化**
3. **用户反馈收集**
4. **准备正式上线**

**开发团队**: FamilyTree Team  
**项目维护**: tingwing  
**项目邮箱**: support@familytree.com  
**GitHub仓库**: https://github.com/tingwing/familyTree

---

**感谢使用多家族族谱 SaaS 平台！** 🎊

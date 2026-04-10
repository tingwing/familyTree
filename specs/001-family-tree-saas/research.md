# 技术栈研究：多家族族谱 SaaS 平台

**日期**: 2026-04-10 | **阶段**: Phase 0 - 技术栈研究

## 研究目标

为多家族族谱 SaaS 平台 MVP（Phase 1）选择合适的技术栈，确保：
- 符合宪法原则（简洁性、用户体验、数据完整性、测试质量、可观察性）
- 支持快速开发和 MVP 验证（3-4 个月）
- 良好的开发体验和生态系统
- 可扩展性和可维护性
- 符合中国市场环境（未来微信集成）

## 后端技术栈选项

### 选项 1: Python + FastAPI（推荐）

**技术组合**:
- 语言: Python 3.11+
- 框架: FastAPI
- ORM: SQLAlchemy 2.0+（异步支持）
- 数据库: PostgreSQL 15+
- 认证: PyJWT + Passlib
- 测试: pytest + pytest-asyncio

**优势**:
- ✅ 开发速度快，语法简洁
- ✅ FastAPI 自动生成 OpenAPI 文档，便于前端集成
- ✅ SQLAlchemy 成熟稳定，异步性能良好
- ✅ Python 生态丰富（数据处理、图像处理）
- ✅ 测试框架完善，易于实现高测试覆盖率
- ✅ 团队学习曲线平缓
- ✅ 符合简洁性优先原则

**劣势**:
- ⚠️ 运行时性能不如 Go/Rust（但对于 MVP 足够）
- ⚠️ GIL 限制并发（可通过异步框架缓解）

**适用场景**:
- 快速 MVP 开发
- 团队熟悉 Python
- 数据处理和 AI 功能未来扩展

### 选项 2: Node.js + Express/TypeScript

**技术组合**:
- 语言: TypeScript 5.0+
- 框架: Express 或 Fastify
- ORM: Prisma 或 TypeORM
- 数据库: PostgreSQL 15+
- 认证: jsonwebtoken + bcrypt
- 测试: Jest

**优势**:
- ✅ 前后端统一语言，降低认知负担
- ✅ TypeScript 提供类型安全
- ✅ Node.js 异步 I/O 性能良好
- ✅ 生态系统活跃，npm 包丰富
- ✅ 微信小程序开发使用 JavaScript，技术栈统一

**劣势**:
- ⚠️ 回调/异步复杂性（虽然 async/await 改善）
- ⚠️ 动态类型需要严格 TypeScript 配置

**适用场景**:
- 团队熟悉 JavaScript/TypeScript
- 前后端统一技术栈
- 未来微信小程序开发便利

### 选项 3: Go + Gin/Axum

**技术组合**:
- 语言: Go 1.21+
- 框架: Gin 或 Axum（Rust）
- ORM: GORM 或 sqlx
- 数据库: PostgreSQL 15+
- 认证: golang-jwt/jwt
- 测试: 标准库 testing

**优势**:
- ✅ 运行时性能优秀
- ✅ 编译型语言，部署简单
- ✅ 并发模型（goroutine）适合高并发场景
- ✅ 类型安全，编译时检查
- ✅ 标准库完善，依赖少

**劣势**:
- ⚠️ 开发速度较慢（相比 Python/Node）
- ⚠️ 生态系统相对较小
- ⚠️ 学习曲线较陡
- ⚠️ 反射机制不如动态语言灵活

**适用场景**:
- 性能要求极高
- 团队熟悉 Go
- 长期可维护性优先

### 选项 4: Rust + Actix/Axum

**技术组合**:
- 语言: Rust 1.75+
- 框架: Actix-web 或 Axum
- ORM: SeaORM 或 sqlx
- 数据库: PostgreSQL 15+
- 认证:jsonwebtoken
- 测试: 内置测试框架

**优势**:
- ✅ 内存安全，无 GC 暂停
- ✅ 极佳的性能和并发处理能力
- ✅ 类型系统强大，编译时检查
- ✅ Cargo 包管理器优秀

**劣势**:
- ⚠️ 学习曲线陡峭（所有权、借用、生命周期）
- ⚠️ 开发速度较慢
- ⚠️ 生态系统较小，包质量参差不齐
- ⚠️ 编译时间较长

**适用场景**:
- 性能和安全性要求极高
- 团队有 Rust 经验
- 长期基础设施项目

## 前端技术栈选项

### 选项 1: React + TypeScript + Vite（推荐）

**技术组合**:
- 框架: React 18+
- 语言: TypeScript 5.0+
- 构建工具: Vite
- 状态管理: Zustand 或 Redux Toolkit
- 路由: React Router v6
- UI 组件库: Ant Design 或 Arco Design（字节跳动）
- 图形可视化: D3.js 或 ECharts（百度）
- 测试: Vitest + Testing Library

**优势**:
- ✅ 生态系统成熟，组件丰富
- ✅ TypeScript 类型安全
- ✅ Vite 构建速度快，开发体验好
- ✅ Ant Design/Arco Design 提供企业级 UI 组件（支持中文）
- ✅ ECharts 在中国数据可视化领域广泛应用
- ✅ React 学习曲线平缓
- ✅ 社区活跃，问题解决容易

**劣势**:
- ⚠️ React 生态系统庞大，选择过多可能导致决策疲劳
- ⚠️ 包体积可能较大（可通过 tree-shaking 优化）

**适用场景**:
- 快速开发企业级 Web 应用
- 团队熟悉 React
- 需要丰富的 UI 组件和图形可视化

### 选项 2: Vue 3 + TypeScript + Vite

**技术组合**:
- 框架: Vue 3
- 语言: TypeScript 5.0+
- 构建工具: Vite
- 状态管理: Pinia
- 路由: Vue Router
- UI 组件库: Element Plus 或 Arco Design Vue
- 图形可视化: ECharts
- 测试: Vitest + Vue Testing Library

**优势**:
- ✅ Vue 3 性能优秀（Composition API）
- ✅ 模板语法直观，学习曲线平缓
- ✅ Vite 原生支持 Vue
- ✅ Element Plus 在中国社区活跃
- ✅ 中文文档完善
- ✅ 响应式系统简单易用

**劣势**:
- ⚠️ 生态系统相对 React 较小
- ⚠️ 某些高级库可能不如 React 生态丰富

**适用场景**:
- 中国团队（中文文档完善）
- 快速原型开发
- 团队熟悉 Vue

### 选项 3: Svelte + TypeScript + Vite

**技术组合**:
- 框架: Svelte 4+
- 语言: TypeScript 5.0+
- 构建工具: Vite
- 状态管理: Svelte Stores
- 路由: SvelteKit
- UI 组件库: Skeleton UI 或 Carbon Components Svelte
- 图形可视化: D3.js 或 ECharts
- 测试: Vitest + Testing Library

**优势**:
- ✅ 编译时优化，运行时性能极佳
- ✅ 包体积小
- ✅ 语法简洁，无虚拟 DOM
- ✅ 响应式系统直观

**劣势**:
- ⚠️ 生态较小，组件库有限
- ⚠️ 学习曲线（与 React/Vue 不同）
- ⚠️ 企业级应用案例较少
- ⚠️ 中文资源有限

**适用场景**:
- 性能优先
- 小型团队
- 实验性项目

## 数据库选择

### PostgreSQL（强烈推荐）

**理由**:
- ✅ JSON 支持：族谱元数据、历史信息可以灵活存储
- ✅ 复杂关系查询：递归查询支持族谱层级遍历
- ✅ 全文搜索：内置 tsvector 支持成员搜索
- ✅ 事务完整性：确保数据一致性（宪法原则 III）
- ✅ 扩展性：支持分片、读写分离
- ✅ 成熟稳定：生产环境验证
- ✅ 开源免费：降低基础设施成本

**MVP 配置**:
- PostgreSQL 15+
- 连接池：pgbouncer 或应用层连接池
- 备份：WAL 归档 + 定期全量备份
- 监控：Prometheus + Grafana

### MySQL（不推荐）

**原因**:
- ⚠️ JSON 支持不如 PostgreSQL 成熟
- ⚠️ 递归查询需要复杂工作表
- ⚠️ 全文搜索功能有限
- ⚠️ 规范提到的性能优化基于 PostgreSQL

## 图形可视化库选择

### ECharts（推荐）

**理由**:
- ✅ 在中国数据可视化领域广泛应用
- ✅ 支持树形图、关系图等多种图表类型
- ✅ 中文文档完善
- ✅ 性能优秀，支持大数据量
- ✅ 由百度开源，社区活跃
- ✅ 易于集成到 React/Vue/Svelte

### D3.js

**优势**:
- ✅ 极度灵活，可定制性高
- ✅ 强大的数据驱动文档（DOM 操作）
- ✅ 生态系统成熟

**劣势**:
- ⚠️ 学习曲线陡峭
- ⚠️ 需要更多底层 DOM 操作
- ⚠️ 包体积较大

## 推荐技术栈

### 后端: Python + FastAPI

**理由**:
- 符合简洁性优先原则
- 开发速度快，适合 MVP 验证
- FastAPI 自动生成文档，前后端协作顺畅
- Python 生态丰富，便于未来 AI 功能集成
- 测试框架完善，易于实现 70% 测试覆盖率

**具体依赖**:
```python
# requirements.txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
alembic==1.13.1
asyncpg==0.29.0
pydantic==2.5.3
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pytest==7.4.4
pytest-asyncio==0.23.3
httpx==0.26.0
```

### 前端: React + TypeScript + Vite

**理由**:
- 生态系统成熟，组件丰富
- TypeScript 类型安全
- Vite 构建速度快，开发体验好
- Ant Design 提供企业级 UI 组件
- ECharts 支持族谱可视化
- 中国团队资源丰富

**具体依赖**:
```json
// package.json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.21.1",
    "antd": "^5.12.8",
    "echarts": "^5.4.3",
    "echarts-for-react": "^3.0.2",
    "zustand": "^4.4.7",
    "axios": "^1.6.5",
    "dayjs": "^1.11.10",
    "react-query": "^3.39.3"
  },
  "devDependencies": {
    "vite": "^5.0.12",
    "typescript": "^5.3.3",
    "@types/react": "^18.2.48",
    "@types/react-dom": "^18.2.18",
    "vitest": "^1.2.1",
    "@testing-library/react": "^14.1.2",
    "@testing-library/jest-dom": "^6.2.0",
    "eslint": "^8.56.0",
    "prettier": "^3.2.4"
  }
}
```

### 基础设施: Docker + PostgreSQL

**部署架构**:
```yaml
# docker-compose.yml（开发环境）
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/familytree
    depends_on:
      - db
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=familytree
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

## 技术风险评估

### 低风险
- PostgreSQL 数据库：成熟稳定
- Docker 容器化：行业标准
- React 前端：广泛使用
- FastAPI 后端：生产验证

### 中风险
- 图形可视化性能：1000+ 成员族谱渲染需要优化
- 关系验证逻辑：复杂关系可能导致性能问题
- 并发编辑冲突：乐观锁机制需要充分测试

### 缓解措施
- 图形渲染：虚拟滚动、懒加载、WebGL 加速
- 关系查询：数据库索引、缓存（Redis）、查询优化
- 并发控制：乐观锁 + 冲突检测 + 用户友好的合并提示

## 技术栈决策表

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 后端语言 | Python 3.11+ | 开发速度快，生态丰富，符合简洁性原则 |
| 后端框架 | FastAPI | 自动文档生成，异步性能好，类型安全 |
| ORM | SQLAlchemy 2.0+ | 成熟稳定，异步支持，关系查询能力强 |
| 数据库 | PostgreSQL 15+ | JSON 支持，递归查询，符合性能要求 |
| 前端框架 | React 18+ | 生态成熟，组件丰富，团队熟悉 |
| 前端语言 | TypeScript 5.0+ | 类型安全，减少运行时错误 |
| 构建工具 | Vite | 构建速度快，开发体验好 |
| UI 组件库 | Ant Design | 企业级组件，中文支持好 |
| 图形可视化 | ECharts | 中国广泛应用，适合族谱可视化 |
| 状态管理 | Zustand | 轻量级，API 简洁，符合简洁性原则 |
| API 客户端 | axios | 广泛使用，拦截器支持好 |
| 测试框架 | pytest / Vitest | 生态完善，易于实现测试覆盖率 |
| 容器化 | Docker | 行业标准，便于部署和扩展 |

## 下一步行动

1. ✅ 技术栈研究完成
2. ⏭️ Phase 1：数据模型设计（`data-model.md`）
3. ⏭️ Phase 1：快速开始指南（`quickstart.md`）
4. ⏭️ Phase 1：API 契约定义（`contracts/`）
5. ⏭️ Phase 2：任务分解（`tasks.md`，通过 `/speckit.tasks`）

**技术栈确认**: 推荐使用 **Python + FastAPI**（后端）和 **React + TypeScript + Vite**（前端），配合 **PostgreSQL** 数据库。此技术栈符合宪法原则，支持快速 MVP 开发，并为未来扩展奠定基础。

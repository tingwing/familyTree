# 实施计划：多家族族谱 SaaS 平台（MVP 需求整理版）

**分支**: `002-refine-requirements` | **日期**: 2026-04-13 | **规范**: [spec.md](./spec.md)
**输入**: 来自 `/specs/002-refine-requirements/spec.md` 的功能规范

**注意**: 本文件由 `/speckit.plan` 流程生成，覆盖 Phase 0（研究）与 Phase 1（设计与契约）成果。

## 摘要

本阶段目标是将整理后的 MVP 规格落地为可执行的实现蓝图，重点覆盖两条核心用户旅程：

1. 用户注册登录后创建并维护族谱（成员、关系、历史信息）
2. 用户搜索并申请加入现有族谱，管理员审核并授予角色权限

计划采用现有仓库的前后端分离 Web 架构：后端负责多租户隔离、关系校验、权限与审计；前端负责族谱可视化、协作流程与统一错误/加载反馈。所有设计以宪法约束为先，优先保障数据完整性与用户体验。

## 技术上下文

**语言/版本**:
- 后端: Python 3.11
- 前端: TypeScript 5.x + React 18

**主要依赖**:
- 后端: FastAPI（API 层）, SQLAlchemy（数据访问）, Pydantic（输入输出校验）
- 前端: React Router, Ant Design, TanStack Query, Zustand, ECharts, Axios

**存储**:
- 主存储: PostgreSQL（族谱核心数据）
- 辅助: Redis（缓存与短期会话/任务状态）

**测试**:
- 后端: pytest（unit/integration）
- 前端: vitest + Testing Library（unit）, Playwright（E2E）

**目标平台**:
- Web（桌面与移动浏览器）

**项目类型**:
- Web SaaS（前后端分离）

**性能目标**:
- 关键页面首屏可交互时间 < 2 秒（常规网络）
- 关键 API 响应时间 < 500ms（P95）
- 成员新增/编辑结果反馈 < 3 秒（P95）

**约束**:
- 严格限定 MVP 范围，不引入微信/AI/订阅/社区/导出
- 必须执行角色隔离与数据隔离，不允许跨族谱越权读取
- 关键路径测试覆盖率目标需满足宪法要求（>=80%）

**规模/范围**:
- MVP 核心故事: 2 条（创建维护 + 搜索加入）
- 关键实体: User / FamilyTree / FamilyMember / Relationship / JoinRequest / RoleAssignment / AuditRecord
- 初始并发目标: 500 同时在线用户

## 宪法检查

*关卡：Phase 0 研究前必须通过。Phase 1 设计后重新检查。*

### Phase 0 前检查

- ✅ **简洁优先**: 本计划仅覆盖 MVP 必要能力，已明确排除非 MVP 功能。
- ✅ **用户体验至上**: 统一错误反馈、加载状态、冲突提示已进入核心范围。
- ✅ **数据完整性不可协商**: 关系校验、并发冲突检测、审计留痕为强制能力。
- ✅ **测试质量保证**: 关键旅程必须具备单元 + 集成 + E2E 测试路径，覆盖率目标对齐 80%。
- ✅ **可观察性与可维护性**: 审计记录和关键错误日志纳入基础设计。

**Gate 结论**: 通过，可进入 Phase 0 研究。

### Phase 1 后复检

- ✅ 研究文档已消除技术上下文中的不确定项。
- ✅ 数据模型定义了完整关系、约束与状态流转。
- ✅ 契约文档覆盖了核心用户与管理流程接口。
- ✅ 快速验收流程可执行，能验证两条 MVP 核心用户故事。

**Gate 结论**: 通过，可进入 `/speckit.tasks`。

## 项目结构

### 文档（本功能）

```text
specs/002-refine-requirements/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── api-endpoints.md
└── tasks.md
```

### 源代码（仓库根目录）

```text
backend/
├── src/
│   ├── models/
│   ├── services/
│   ├── api/
│   ├── db/
│   └── utils/
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── store/
│   └── utils/
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/
```

**结构决策**: 采用现有的前后端分离 Web 结构，复用仓库已建立的技术栈与测试体系，避免为 MVP 引入额外架构复杂度。

## 复杂度追踪

> **仅在宪法检查有必须论证的违例时填写**

当前无必须豁免的宪法违例。

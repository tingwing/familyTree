# Tasks: 多家族族谱 SaaS 平台

**Input**: Design documents from `/specs/001-family-tree-saas/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

---

## ⚠️ 强制测试执行要求

**核心原则**：每开发完成一个模块必须做单元测试，单元测试成功之后再做下一个任务。

### 模块开发完整流程

```
开发流程（后端 Model/Service/API）：
┌─────────────────────────────────────┐
│ 1. 编写模块代码                    │
│    (实现功能逻辑）                 │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 2. 编写单元测试                  │
│    - 所有公共方法必须测试          │
│    - 边界情况必须覆盖              │
│    - 错误处理必须覆盖              │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 3. 运行单元测试                  │
│    - pytest test_module.py -v       │
│    - 必须 100% 通过                │
│    - 无跳过（no skipped）        │
│    - 无挂起（no xfailed）        │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 4. 检查测试覆盖率                 │
│    - 必须达到模块目标            │
│    - Model: 80%, Service: 75%   │
│    - API: 70%, Utils: 80%         │
└────────────────┬────────────────────┘
             │
             ▼
    ✅ 测试通过且覆盖率达标？
             ├─ 否 → 修复代码，返回步骤 2
             └─ 是 → 继续下一步
             │
             ▼
┌─────────────────────────────────────┐
│ 5. 提交代码到版本控制            │
│    - git commit（必须包含测试）    │
└────────────────┬────────────────────┘
             │
             ▼
    ✅ 可以开始下一个模块了吗？
             ├─ 否 → 继续下一个模块开发
             └─ 是 → 提交代码到远程仓库
```

```
开发流程（前端 Component/Hook/State）：
┌─────────────────────────────────────┐
│ 1. 编写组件代码                  │
│    (实现 UI 和交互逻辑）             │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 2. 编写单元测试                  │
│    - 所有组件/Hooks 必须测试      │
│    - 用户交互必须覆盖              │
│    - 状态变化必须覆盖              │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 3. 运行单元测试                  │
│    - npm test -- tests/unit/     │
│    - 必须 100% 通过                │
│    - 无跳过（no skipped）        │
│    - 无挂起（no xfailed）        │
└────────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│ 4. 检查测试覆盖率                 │
│    - 必须达到模块目标            │
│    - Components: 75%, Services: 70%│
│    - Hooks: 70%, Utils: 80%      │
└────────────────┬────────────────────┘
             │
             ▼
    ✅ 测试通过且覆盖率达标？
             ├─ 否 → 修复代码，返回步骤 2
             └─ 是 → 继续下一步
             │
             ▼
┌─────────────────────────────────────┐
│ 5. 提交代码到版本控制            │
│    - git commit（必须包含测试）    │
└────────────────┬────────────────────┘
             │
             ▼
    ✅ 可以开始下一个模块了吗？
             ├─ 否 → 继续下一个模块开发
             └─ 是 → 提交代码到远程仓库
```

### 测试覆盖率目标（按模块类型）

**后端模块**：
| 模块类型 | 目标覆盖率 | 示例文件 |
|---------|-----------|----------|
| Model 层 | 80% | `test_user_model.py`, `test_family_tree_model.py` |
| Service 层 | 75% | `test_family_tree_service.py`, `test_member_service.py` |
| API 层 | 70% | `test_family_tree_api.py`, `test_member_api.py` |
| Utils 层 | 80% | `test_relationships.py`, `test_dates.py` |

**前端模块**：
| 模块类型 | 目标覆盖率 | 示例文件 |
|---------|-----------|----------|
| Components 层 | 75% | `test_MemberCard.test.tsx`, `test_AddMemberForm.test.tsx` |
| Services 层 | 70% | `test_familyTrees.service.test.ts`, `test_members.service.test.ts` |
| Utils 层 | 80% | `test_validation.test.ts`, `test_formatting.test.ts` |
| Hooks 层 | 70% | `test_useFamilyTree.hook.test.ts`, `test_useMembers.hook.test.ts` |

### CI/CD 质量门禁触发条件

**阻止合并（必须条件）**：
- ❌ 单元测试有失败
- ❌ 单元测试有跳过（skipped tests）
- ❌ 单元测试有挂起（xfailed tests）
- ❌ 测试覆盖率低于模块目标 5% 以上
- ❌ 代码质量评分低于 B 级

**警告但允许（可合并）**：
- ⚠️ 性能测试未通过基准线
- ⚠️ 集成测试失败（但不阻止开发）
- ⚠️ 非关键路径的小测试失败

### 任务清单中的测试任务格式

**每个主要实现任务后必须添加测试任务**：

```
示例：
- [ ] T0XX [US1] Create family tree service in backend/src/services/family_tree.py

**单元测试（T0XX完成后必须完成）**：
- [ ] T0XX-UT-01 [P] Create unit tests for family tree service in backend/tests/unit/test_family_tree_service.py
  - Test all CRUD operations
  - Test member management logic
  - Test error handling
  - Run: `pytest tests/unit/test_family_tree_service.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 75%

**⚠️ 进入条件**：T0XX-UT-01 必须通过且覆盖率达标，才能开始下一个 T 任务
```

### 禁止行为

**严格禁止**：
- ❌ 在单元测试未通过时提交代码到主分支
- ❌ 跳过测试以加快开发速度
- ❌ 临时注释掉失败的测试
- ❌ 合并覆盖率未达标的代码

---

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

### Backend Setup

- [ ] T001 [P] Initialize Python project with FastAPI and SQLAlchemy dependencies in backend/requirements.txt
- [ ] T002 [P] Create backend directory structure per plan.md (backend/src/{models,services,api,db,utils,config})
- [ ] T003 [P] Configure pytest with async support in backend/pyproject.toml
- [ ] T004 [P] Setup Docker Compose for development environment (PostgreSQL, Redis, backend, frontend) in docker-compose.yml
- [ ] T005 [P] Create Dockerfile for backend in backend/Dockerfile

### Frontend Setup

- [ ] T006 [P] Initialize React + TypeScript + Vite project in frontend/ directory
- [ ] T007 [P] Create frontend directory structure per plan.md (frontend/src/{components,pages,services,store,utils,types})
- [ ] T008 [P] Install and configure Ant Design components in frontend/package.json
- [ ] T009 [P] Install and configure ECharts for visualization in frontend/package.json
- [ ] T010 [P] Configure ESLint and Prettier in frontend/.eslintrc.json and frontend/.prettierrc

### Development Tools Setup

- [ ] T011 [P] Setup GitLab CI pipeline in .gitlab-ci.yml for backend testing
- [ ] T012 [P] Setup GitLab CI pipeline in .gitlab-ci.yml for frontend testing
- [ ] T013 [P] Configure Ruff and Black for Python code quality in backend/pyproject.toml
- [ ] T014 [P] Setup SonarQube configuration for code quality gates in sonar-project.properties

**Checkpoint**: Development environment ready - foundational work can begin

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Models

- [ ] T015 [P] Create database connection and session management in backend/src/db/connection.py
- [ ] T016 [P] Create User model in backend/src/models/user.py (per data-model.md)
- [ ] T017 [P] Create FamilyTree model in backend/src/models/family_tree.py (per data-model.md)
- [ ] T018 [P] Create FamilyMember model in backend/src/models/family_member.py (per data-model.md)
- [ ] T019 [P] Create FamilyRelationship model in backend/src/models/relationship.py (per data-model.md)
- [ ] T020 [P] Create JoinRequest model in backend/src/models/join_request.py (per data-model.md)
- [ ] T021 [P] Create AuditLog model in backend/src/models/audit_log.py (per data-model.md)
- [ ] T022 Setup Alembic migration framework in backend/src/db/migrations/env.py

### Authentication & Authorization

- [ ] T023 [P] Implement JWT token generation and validation in backend/src/services/auth.py
- [ ] T024 [P] Implement password hashing with bcrypt in backend/src/services/auth.py
- [ ] T025 [P] Implement authentication middleware in backend/src/api/middleware/auth.py
- [ ] T026 [P] Implement RBAC permission checking in backend/src/services/auth.py (5 roles: owner, admin, editor, viewer)
- [ ] T027 [P] Create user registration endpoint in backend/src/api/v1/auth.py (per contracts/api-endpoints.md)
- [ ] T028 [P] Create user login endpoint in backend/src/api/v1/auth.py (per contracts/api-endpoints.md)
- [ ] T029 [P] Create user profile endpoint in backend/src/api/v1/auth.py

### Core Utilities

- [ ] T030 [P] Implement relationship validation logic in backend/src/utils/relationships.py (birth/death date consistency, no cycles)
- [ ] T031 [P] Implement date validation utilities in backend/src/utils/dates.py
- [ ] T032 [P] Implement data validation utilities in backend/src/utils/validation.py
- [ ] T033 [P] Configure logging with structlog in backend/src/config/settings.py
- [ ] T034 [P] Setup environment configuration management in backend/src/config/settings.py

### Frontend Foundation

- [ ] T035 [P] Create React Router configuration in frontend/src/App.tsx
- [ ] T036 [P] Setup Zustand store for UI state in frontend/src/store/ui.ts
- [ ] T037 [P] Setup TanStack Query for server state in frontend/src/store/family_tree.ts
- [ ] T038 [P] Create API client with axios in frontend/src/services/api.ts
- [ ] T039 [P] Create authentication API client in frontend/src/services/auth.ts
- [ ] T040 [P] Create global error handling in frontend/src/utils/errorHandler.ts
- [ ] T041 [P] Create loading state management in frontend/src/components/common/Loading.tsx
- [ ] T042 [P] Create error message component in frontend/src/components/common/ErrorMessage.tsx

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and Manage Family Tree (Priority: P1) 🎯 MVP

**Goal**: Users can register accounts and create their own family trees with detailed member information including relationships, life events, and family history. Users can view family trees in multiple visualization formats (hierarchical, radial, traditional vertical/horizontal layouts).

**Independent Test**: A single user can register, create a family tree, add members with relationships, and view multiple chart formats without any other features.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T043 [P] [US1] Contract test for family tree CRUD endpoints in backend/tests/contract/test_family_tree.py
- [ ] T044 [P] [US1] Integration test for create family tree journey in backend/tests/integration/test_create_tree.py
- [ ] T045 [P] [US1] Contract test for member CRUD endpoints in backend/tests/contract/test_member.py
- [ ] T046 [P] [US1] E2E test for family tree creation and visualization in frontend/tests/e2e/test_family_tree_creation.cy.ts
- [ ] T047 [P] [US1] E2E test for member addition with relationship validation in frontend/tests/e2e/test_member_creation.cy.ts

### Implementation for User Story 1

#### Backend - Family Tree Core

**⚠️ 测试要求**：在完成本章节所有任务后，必须先通过单元测试才能继续

- [ ] T048 [US1] Create family tree service in backend/src/services/family_tree.py (CRUD operations, member management)

**单元测试（T048完成后必须完成）**：
- [ ] T048-UT-01 [P] Create unit tests for family tree service in backend/tests/unit/test_family_tree_service.py
  - Test all CRUD operations
  - Test member management logic
  - Test error handling
  - Run: `pytest tests/unit/test_family_tree_service.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 75%

- [ ] T048-UT-02 [P] Create unit tests for family tree model in backend/tests/unit/test_family_tree_model.py
  - Test all model validations
  - Test relationship constraints
  - Test soft delete behavior
  - Run: `pytest tests/unit/test_family_tree_model.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 80%

- [ ] T048-UT-03 [P] Create unit tests for family tree API endpoints in backend/tests/unit/test_family_tree_api.py
  - Test all CRUD endpoints
  - Test permission checks
  - Test error responses
  - Run: `pytest tests/unit/test_family_tree_api.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 70%

**⚠️ 进入条件**：所有 T048-UT-01、T048-UT-02、T048-UT-03 必须通过且覆盖率达标，才能开始 T049 任务

- [ ] T049 [US1] Create member service in backend/src/services/member.py (member CRUD, relationship management)

**单元测试（T049完成后必须完成）**：
- [ ] T049-UT-01 [P] Create unit tests for member service in backend/tests/unit/test_member_service.py
  - Test member CRUD operations
  - Test relationship validation logic
  - Test conflict detection
  - Run: `pytest tests/unit/test_member_service.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 75%

- [ ] T049-UT-02 [P] Create unit tests for member model in backend/tests/unit/test_member_model.py
  - Test all model validations
  - Test generation constraints
  - Test soft delete behavior
  - Run: `pytest tests/unit/test_member_model.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 80%

- [ ] T049-UT-03 [P] Create unit tests for member API endpoints in backend/tests/unit/test_member_api.py
  - Test all CRUD endpoints
  - Test relationship creation/deletion
  - Test conflict responses
  - Run: `pytest tests/unit/test_member_api.py -v`
  - Requirement: 100% pass rate, no skipped tests
  - Coverage target: 70%

**⚠️ 进入条件**：所有 T049-UT-01、T049-UT-02、T049-UT-03 必须通过且覆盖率达标，才能开始 T050 任务

- [ ] T050 [US1] Create visualization service in backend/src/services/visualization.py (data transformation for chart formats)
- [ ] T049 [US1] Create member service in backend/src/services/member.py (member CRUD, relationship management)
- [ ] T050 [US1] Create visualization service in backend/src/services/visualization.py (data transformation for chart formats)
- [ ] T051 [US1] Implement family tree creation endpoint in backend/src/api/v1/family_trees.py (POST /api/v1/family-trees)
- [ ] T052 [US1] Implement family tree retrieval endpoint in backend/src/api/v1/family_trees.py (GET /api/v1/family-trees/{id})
- [ ] T053 [US1] Implement family tree update endpoint in backend/src/api/v1/family_trees.py (PUT /api/v1/family-trees/{id})
- [ ] T054 [US1] Implement family tree deletion endpoint in backend/src/api/v1/family_trees.py (DELETE /api/v1/family-trees/{id})
- [ ] T055 [US1] Implement member creation endpoint in backend/src/api/v1/members.py (POST /api/v1/family-trees/{tree_id}/members)
- [ ] T056 [US1] Implement member update endpoint in backend/src/api/v1/members.py (PUT /api/v1/members/{member_id})
- [ ] T057 [US1] Implement member deletion endpoint in backend/src/api/v1/members.py (DELETE /api/v1/members/{member_id})
- [ ] T058 [US1] Implement relationship creation endpoint in backend/src/api/v1/relationships.py (POST /api/v1/relationships)
- [ ] T059 [US1] Implement relationship deletion endpoint in backend/src/api/v1/relationships.py (DELETE /api/v1/relationships/{id})
- [ ] T060 [US1] Implement hierarchical tree data endpoint in backend/src/api/v1/visualizations.py (GET /api/v1/family-trees/{id}/visualization/hierarchical)
- [ ] T061 [US1] Implement radial tree data endpoint in backend/src/api/v1/visualizations.py (GET /api/v1/family-trees/{id}/visualization/radial)
- [ ] T062 [US1] Implement vertical layout data endpoint in backend/src/api/v1/visualizations.py (GET /api/v1/family-trees/{id}/visualization/vertical)
- [ ] T063 [US1] Implement horizontal layout data endpoint in backend/src/api/v1/visualizations.py (GET /api/v1/family-trees/{id}/visualization/horizontal)
- [ ] T064 [US1] Add optimistic locking (version field) to FamilyTree and FamilyMember models in backend/src/models/
- [ ] T065 [US1] Add conflict detection and response in member update endpoint in backend/src/api/v1/members.py

#### Backend - Family History

- [ ] T066 [US1] Update FamilyTree model with family history fields in backend/src/models/family_tree.py (hall_name, origin, migration_history, family_motto, family_rules, family_assets)
- [ ] T067 [US1] Implement family history retrieval endpoint in backend/src/api/v1/family_trees.py (GET /api/v1/family-trees/{id}/history)
- [ ] T068 [US1] Implement family history update endpoint in backend/src/api/v1/family_trees.py (PUT /api/v1/family-trees/{id}/history)

#### Backend - PDF Export

- [ ] T069 [US1] Create PDF export service in backend/src/services/export.py (ReportLab-based)
- [ ] T070 [US1] Implement PDF export endpoint in backend/src/api/v1/exports.py (POST /api/v1/family-trees/{id}/export/pdf)
- [ ] T071 [US1] Add export job tracking in backend/src/models/export_job.py (status, progress, file_url)
- [ ] T072 [US1] Setup Celery task for async PDF generation in backend/tasks/exports.py

#### Frontend - Authentication Pages

- [ ] T073 [US1] Create Login page component in frontend/src/pages/Login.tsx
- [ ] T074 [US1] Create Register page component in frontend/src/pages/Register.tsx
- [ ] T075 [US1] Implement login form with validation in frontend/src/components/auth/LoginForm.tsx
- [ ] T076 [US1] Implement registration form with validation in frontend/src/components/auth/RegisterForm.tsx

#### Frontend - Family Tree Management

- [ ] T077 [US1] Create Dashboard page component in frontend/src/pages/Dashboard.tsx
- [ ] T078 [US1] Create FamilyTreeDetail page component in frontend/src/pages/FamilyTreeDetail.tsx
- [ ] T079 [US1] Create FamilyTreeView component in frontend/src/components/family_tree/FamilyTreeView.tsx (hierarchical chart)
- [ ] T080 [US1] Create RadiationChart component in frontend/src/components/family_tree/RadiationChart.tsx (radial chart)
- [ ] T081 [US1] Create VerticalLayout component in frontend/src/components/family_tree/VerticalLayout.tsx (traditional vertical)
- [ ] T082 [US1] Create HorizontalLayout component in frontend/src/components/family_tree/HorizontalLayout.tsx (traditional horizontal)
- [ ] T083 [US1] Create AddMemberForm component in frontend/src/components/family_tree/AddMemberForm.tsx (member creation with relationships)
- [ ] T084 [US1] Create EditMemberForm component in frontend/src/components/family_tree/EditMemberForm.tsx (member editing)
- [ ] T085 [US1] Create MemberCard component in frontend/src/components/family_tree/MemberCard.tsx (member display card)
- [ ] T086 [US1] Create MemberList component in frontend/src/components/family_tree/MemberList.tsx (with react-window for virtualization)
- [ ] T087 [US1] Create RelationshipEditor component in frontend/src/components/family_tree/RelationshipEditor.tsx (add/remove relationships)
- [ ] T088 [US1] Create FamilyHistory component in frontend/src/components/family_tree/FamilyHistory.tsx (display family history)
- [ ] T089 [US1] Create ExportPDF component in frontend/src/components/export/ExportPDF.tsx (PDF export with watermark)

#### Frontend - API Integration

- [ ] T090 [US1] Create family tree API client in frontend/src/services/family_trees.ts (CRUD operations)
- [ ] T091 [US1] Create member API client in frontend/src/services/members.ts (member operations)
- [ ] T092 [US1] Create relationship API client in frontend/src/services/relationships.ts (relationship operations)
- [ ] T093 [US1] Create export API client in frontend/src/services/exports.ts (PDF export)
- [ ] T094 [US1] Integrate all family tree API calls with TanStack Query in frontend/src/store/family_tree.ts

#### Frontend - State Management

- [ ] T095 [US1] Create family tree store in frontend/src/store/family_tree.ts (family tree state with TanStack Query)
- [ ] T096 [US1] Create member store in frontend/src/store/member.ts (member state with TanStack Query)
- [ ] T097 [US1] Create visualization store in frontend/src/store/visualization.ts (current chart format and layout)
- [ ] T098 [US1] Create UI store updates in frontend/src/store/ui.ts (selected member, side panel visibility)

#### Frontend - Error Handling & Logging

- [ ] T099 [US1] Add API error handling for family tree operations in frontend/src/utils/errorHandler.ts (validation errors, conflicts)
- [ ] T100 [US1] Add user-friendly error messages for relationship validation conflicts in frontend/src/utils/errorMessages.ts
- [ ] T101 [US1] Implement loading states for all family tree operations in frontend/src/components/common/Loading.tsx
- [ ] T102 [US1] Add operation logging for user actions in backend/src/services/audit_service.py (audit log entries)

**Checkpoint**: User Story 1 complete - family tree creation and management fully functional and testable independently

---

## Phase 4: User Story 2 - Join Existing Family Trees (Priority: P1) 🎯 MVP

**Goal**: Users can search for existing family trees and request to join them. Administrators review and approve these requests, and users are granted appropriate permissions based on their family relationship.

**Independent Test**: Two users can test - one creates a family tree as administrator, another searches for it, requests to join, and is approved with appropriate permissions.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T103 [P] [US2] Contract test for join request endpoints in backend/tests/contract/test_join_request.py
- [ ] T104 [P] [US2] Integration test for join request approval workflow in backend/tests/integration/test_join_request.py
- [ ] T105 [P] [US2] E2E test for search and join request workflow in frontend/tests/e2e/test_join_request.cy.ts
- [ ] T106 [P] [US2] E2E test for join request approval by admin in frontend/tests/e2e/test_join_approval.cy.ts

### Implementation for User Story 2

#### Backend - Join Request System

- [ ] T107 [US2] Create join request service in backend/src/services/join_request.py (request creation, approval workflow)
- [ ] T108 [US2] Implement family tree search endpoint in backend/src/api/v1/family-trees.py (GET /api/v1/family-trees with search/filter)
- [ ] T109 [US2] Implement join request submission endpoint in backend/src/api/v1/join_requests.py (POST /api/v1/family-trees/{id}/join-requests)
- [ ] T110 [US2] Implement join request retrieval endpoint (for admins) in backend/src/api/v1/join_requests.py (GET /api/v1/join-requests)
- [ ] T111 [US2] Implement join request approval endpoint in backend/src/api/v1/join_requests.py (PUT /api/v1/join-requests/{id}/approve)
- [ ] T112 [US2] Implement join request rejection endpoint in backend/src/api/v1/join_requests.py (PUT /api/v1/join-requests/{id}/reject)
- [ ] T113 [US2] Add permission assignment on approval in backend/src/services/permissions.py (role and permissions based on relationship)
- [ ] T114 [US2] Add join request status tracking in backend/src/models/join_request.py (pending, approved, rejected)

#### Backend - Permission Management

- [ ] T115 [US2] Create UserFamilyTreeRole model in backend/src/models/user_family_tree_role.py (user-family tree relationship with role)
- [ ] T116 [US2] Implement permission checking service in backend/src/services/permissions.py (operation-level permissions)
- [ ] T117 [US2] Add user permissions endpoint in backend/src/api/v1/permissions.py (GET /api/v1/users/{id}/permissions)
- [ ] T118 [US2] Implement role-based access control in all family tree endpoints in backend/src/api/v1/family_trees.py (permission checks)

#### Backend - Notification System

- [ ] T119 [US2] Create notification service in backend/src/services/notification.py (join request approval/rejection notifications)
- [ ] T120 [US2] Implement notification delivery in backend/src/services/notification.py (in-app notifications)

#### Frontend - Search & Discovery

- [ ] T121 [US2] Create FamilyTreeSearch page component in frontend/src/pages/FamilyTreeSearch.tsx (search by name/location)
- [ ] T122 [US2] Create FamilyTreeCard component in frontend/src/components/family_tree/FamilyTreeCard.tsx (search result display)
- [ ] T123 [US2] Create JoinRequestForm component in frontend/src/components/join/JoinRequestForm.tsx (submit join request with relationship info)
- [ ] T124 [US2] Implement search filters in frontend/src/components/common/SearchFilters.tsx (name, location filters)

#### Frontend - Request Management (Admin)

- [ ] T125 [US2] Create JoinRequestsPage component in frontend/src/pages/JoinRequestsPage.tsx (admin view)
- [ ] T126 [US2] Create JoinRequestCard component in frontend/src/components/join/JoinRequestCard.tsx (request display with details)
- [ ] T127 [US2] Create ApproveRejectButtons component in frontend/src/components/join/ApproveRejectButtons.tsx (approve/reject actions)

#### Frontend - My Family Trees

- [ ] T128 [US2] Create MyFamilyTrees page component in frontend/src/pages/MyFamilyTrees.tsx (user's joined family trees)
- [ ] T129 [US2] Create FamilyTreeTile component in frontend/src/components/family_tree/FamilyTreeTile.tsx (display with role/badge)
- [ ] T130 [US2] Update FamilyTreeDetail page to show user role and permissions in frontend/src/pages/FamilyTreeDetail.tsx (role-based UI)

#### Frontend - API Integration

- [ ] T131 [US2] Create join request API client in frontend/src/services/join_requests.py (submit, approve, reject operations)
- [ ] T132 [US2] Create family tree search API client in frontend/src/services/family_trees.ts (search with filters)
- [ ] T133 [US2] Create permissions API client in frontend/src/services/permissions.ts (get user permissions for family trees)
- [ ] T134 [US2] Integrate join request API calls with TanStack Query in frontend/src/store/join_request.ts

#### Frontend - State Management

- [ ] T135 [US2] Create join request store in frontend/src/store/join_request.ts (request status with TanStack Query)
- [ ] T136 [US2] Create permissions store in frontend/src/store/permissions.ts (user permissions per family tree)
- [ ] T137 [US2] Update UI store with permission-aware actions in frontend/src/store/ui.ts (hide/show features based on permissions)

#### Frontend - Error Handling & Notifications

- [ ] T138 [US2] Add API error handling for join request operations in frontend/src/utils/errorHandler.ts (approval errors)
- [ ] T139 [US2] Create notification system in frontend/src/components/common/Notifications.tsx (in-app notifications for join requests)
- [ ] T140 [US2] Add user-friendly messages for join request rejection in frontend/src/utils/errorMessages.ts (explain rejection reasons)
- [ ] T141 [US2] Implement permission-denied UI feedback in frontend/src/components/common/PermissionDenied.tsx (explain when action not allowed)

**Checkpoint**: User Story 2 complete - join existing family trees fully functional and testable independently

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Final polish, performance optimization, and documentation

### Performance Optimization

- [ ] T142 Implement Redis caching for family tree data in backend/src/services/cache_service.py (family tree, members, visualization data)
- [ ] T143 Implement database query optimization (add indexes) in backend/src/db/migrations/ (for frequently queried fields)
- [ ] T144 Implement frontend virtual scrolling for large member lists in frontend/src/components/family_tree/MemberList.tsx (react-window)
- [ ] T145 Implement lazy loading for visualization charts in frontend/src/components/family_tree/ (load data incrementally)

### Security Hardening

- [ ] T146 Add rate limiting to API endpoints in backend/src/api/middleware/rate_limit.py (prevent abuse)
- [ ] T147 Implement input sanitization for all endpoints in backend/src/utils/validation.py (XSS prevention)
- [ ] T148 Add CORS configuration in backend/src/main.py (restrict origins)
- [ ] T149 Add secure headers configuration in backend/src/api/middleware/security.py (Content-Security-Policy, X-Frame-Options)

### Documentation

- [ ] T150 Generate OpenAPI documentation from FastAPI in backend/ (automatic via Swagger UI)
- [ ] T151 Create API usage documentation in docs/api.md (endpoint examples, authentication)
- [ ] T152 Create deployment documentation in docs/deployment.md (Docker, environment setup)
- [ ] T153 Create developer quickstart guide in quickstart.md (setup, run tests, build)

### Monitoring & Observability

- [ ] T154 Setup Prometheus metrics collection in backend/src/config/metrics.py (API response times, error rates)
- [ ] T155 Add structured logging for all operations in backend/src/services/ (follow logging strategy)
- [ ] T156 Setup health check endpoints in backend/src/api/health.py (readiness/liveness probes)

### Code Quality

- [ ] T157 Ensure all code passes Ruff linting in backend/ (run ruff check)
- [ ] T158 Ensure all code passes Black formatting in backend/ (run black check)
- [ ] T159 Ensure all code passes MyPy type checking in backend/ (run mypy check)
- [ ] T160 Ensure all frontend code passes ESLint in frontend/ (run eslint check)
- [ ] T161 Ensure all frontend code passes Prettier in frontend/ (run prettier check)

**Checkpoint**: Production-ready MVP - all core features complete and polished

---

## Dependencies

### Story Dependencies

- **User Story 1** (Create and Manage Family Tree): Independent - can be implemented and tested standalone
- **User Story 2** (Join Existing Family Trees): Depends on User Story 1 (requires family trees to exist before users can join them)

### Execution Order

```
Phase 1 (Setup)
    │
    ├─> Phase 2 (Foundational)
    │      │
    │      └─> Phase 3 (User Story 1 - Create and Manage Family Tree) [MVP Core 1]
    │             │
    │             └─> Phase 4 (User Story 2 - Join Existing Family Trees) [MVP Core 2]
    │                   │
    │                   └─> Phase 5 (Polish & Cross-Cutting Concerns)
```

### Parallel Execution Opportunities

**Phase 1 (Setup)**:
- Backend setup tasks (T001-T005) can run in parallel with frontend setup tasks (T006-T010)
- Development tools setup tasks (T011-T014) can run in parallel after project initialization

**Phase 2 (Foundational)**:
- Database/model tasks (T015-T021) can run in parallel with auth tasks (T023-T028) once basic structure is created
- Core utilities tasks (T030-T033) can run in parallel with frontend foundation tasks (T035-T041)

**Phase 3 (User Story 1)**:
- Backend service tasks (T048-T050) can run in parallel with frontend component tasks (T073-T089)
- Backend API endpoint tasks (T051-T068) can run in parallel with frontend API integration tasks (T090-T102)

**Phase 4 (User Story 2)**:
- Backend join request tasks (T107-T114) can run in parallel with frontend search/join components (T121-T130)
- Backend permission tasks (T115-T118) can run in parallel with frontend state management tasks (T135-T137)

**Phase 5 (Polish)**:
- Performance optimization tasks (T142-T145) can run in parallel with security hardening tasks (T146-T148)
- Documentation tasks (T150-T153) can run in parallel with monitoring setup tasks (T154-T156)

## Implementation Strategy

### MVP First Approach

**MVP Scope**: Phase 1-4 (Tasks T001-T141)
- Contains 2 core user stories (US1 and US2) that deliver primary user value
- All stories can be implemented and tested independently
- Enables rapid market validation within 3-4 months

### Incremental Delivery

**Release Candidates**:
1. **MVP Release**: After Phase 4 (US1 and US2 complete) - Core family tree creation and join functionality
2. **Polished MVP**: After Phase 5 - Performance optimized, security hardened, production-ready

### Feature Rollout Strategy

**Parallel Implementation**:
- User Story 1 and User Story 2 can be developed in parallel after Phase 2 (Foundational) is complete
- This enables faster delivery while maintaining independent testability

**Testing Strategy**:
- Each user story has contract tests written BEFORE implementation
- Integration tests verify complete user journeys
- E2E tests for critical paths
- All tests must pass before code review

## Summary

### Task Statistics

- **Total Tasks**: 161
- **Phase 1 (Setup)**: 14 tasks
- **Phase 2 (Foundational)**: 28 tasks
- **Phase 3 (User Story 1)**: 55 tasks
- **Phase 4 (User Story 2)**: 35 tasks
- **Phase 5 (Polish)**: 29 tasks

### Story Task Distribution

- **User Story 1 (Create and Manage Family Tree)**: 55 tasks
- **User Story 2 (Join Existing Family Trees)**: 35 tasks

### Parallel Execution Opportunities

- **High Parallel Potential**: 40+ tasks can run in parallel across phases
- **Est. Time Savings**: 30-40% vs sequential execution

### MVP Scope

**Core Features** (Delivered in MVP):
1. User registration and authentication
2. Family tree creation and management
3. Member management with relationships
4. Multiple visualization formats (hierarchical, radial, vertical, horizontal)
5. Family history management
6. PDF export functionality
7. Family tree search and discovery
8. Join request system with approval workflow
9. Role-based permissions (5 roles)
10. Audit logging

### Independent Test Criteria

- **User Story 1**: A single user can register, create a family tree from scratch, add members with relationships, view multiple chart formats, export to PDF, and manage family history without any other features
- **User Story 2**: Two users can test the complete join workflow - one creates a family tree as administrator, another searches for it, submits join request, gets approved, and can access the family tree with appropriate permissions

### Quality Gates

- All code passes linting (Ruff, ESLint)
- All code passes formatting (Black, Prettier)
- All code passes type checking (MyPy, TypeScript)
- All tests pass before PR submission
- Code coverage meets minimum standards (backend 70%, frontend 70%)
- All API endpoints documented in OpenAPI/Swagger
- Performance targets met (API < 500ms P95, page load < 2s)

### Next Steps

After completing all tasks:
1. Deploy MVP to staging environment
2. Conduct full integration testing
3. Perform security audit
4. Load testing with expected user volumes
5. Deploy to production
6. Monitor performance and user feedback

---

**Tasks Generated**: 2026-04-10  
**Based on**: plan.md, spec.md, data-model.md, contracts/  
**Feature**: 多家族族谱 SaaS 平台 (001-family-tree-saas)

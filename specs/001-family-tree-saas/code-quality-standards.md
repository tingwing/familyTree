# 代码质量规范：多家族族谱 SaaS 平台

**版本**: v1.0 | **创建日期**: 2026-04-10
**评审人**: 资深开发工程师

---

## 一、Python 代码规范

### 1.1 命名规范

**文件和模块**
- 小写，下划线分隔（`user_service.py`）

**类名**
- 大驼峰（`FamilyTreeService`）

**函数和变量**
- 小写，下划线分隔（`get_family_tree_by_id`）

**常量**
- 大写，下划线分隔（`MAX_RETRY_COUNT`）

**示例**
```python
# ✅ 推荐
class FamilyTreeService:
    async def get_family_tree_by_id(self, tree_id: UUID) -> Optional[FamilyTree]:
        pass
    
    MAX_RETRY_COUNT = 3
    DEFAULT_TIMEOUT = 30

# ❌ 不推荐
class familyTreeService:
    async def GetFamilyTreeByID(self, TreeId: UUID) -> Optional[FamilyTree]:
        pass
```

### 1.2 导入顺序规范

**基于 PEP 8 的导入顺序**
1. 标准库
2. 第三方库
3. 本地应用库
4. 模块内部导入

**示例**
```python
# ✅ 推荐
import os
from typing import Optional, List, Dict
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models import User, FamilyTree
from app.services import auth_service

# ❌ 不推荐
from fastapi import Depends, HTTPException
from typing import Optional, List
import os
from app.models import User
from uuid import UUID
```

**禁止项**
```python
# ❌ 禁止使用
from module import *  # 除非明确需要
```

### 1.3 类型注解规范

**强制要求**
- 所有函数必须有类型注解
- 使用 Python 3.10+ 新语法（`|` 代替 `Union`）
- 泛型类型使用 `TypeVar`

**示例**
```python
# ✅ 推荐
from typing import Optional, List, Dict, TypeVar
from uuid import UUID

T = TypeVar('T')

class FamilyTreeService:
    async def get_family_tree(
        self,
        tree_id: UUID,
        include_members: bool = True,
        include_archived: bool = False
    ) -> Optional[FamilyTree]:
        pass
    
    async def get_multiple_items(
        self,
        item_type: type[T],
        item_ids: List[UUID]
    ) -> Dict[UUID, T]:
        pass
```

### 1.4 字符串格式化

**强制要求**
- 优先使用 f-string（Python 3.6+）
- 避免使用 `%` 格式化
- 避免使用 `+` 拼接多行字符串

### 1.5 错误处理规范

**强制要求**
- 使用自定义异常类
- 明确异常层级
- 异常信息包含足够的上下文
- 不要裸抛出 `Exception`

### 1.6 文档字符串规范

**强制要求**
- 所有模块、类、函数必须有文档字符串
- 使用 Google 风格的文档字符串
- 函数文档包含 Args、Returns、Raises、Examples

---

## 二、TypeScript 代码规范

### 2.1 命名规范

**变量和函数**
- 小驼峰（`userId`, `familyTreeId`）

**类型和接口**
- 大驼峰（`FamilyTree`, `UserModel`）

**示例**
```typescript
// ✅ 推荐
interface FamilyTree {
  id: string;
  name: string;
}

interface IUserService {
  getUserById(id: string): Promise<User>;
}

// ❌ 不推荐
interface family_tree {
  id: string;
  name: string;
}
```

### 2.2 接口和类型定义规范

- 优先使用 `interface` 而不是 `type`
- 组件 Props 使用 `interface` + `readonly`
- API 响应类型使用 `interface`
- 复杂类型使用 `type`

### 2.3 React 组件规范

**函数组件优先**
- Props 使用 `interface` + `readonly`
- 使用 TypeScript 类型
- 使用解构赋值
- 避免嵌套三元表达式

**示例**
```typescript
// ✅ 推荐
interface MemberListProps {
  readonly members: Member[];
  readonly onEdit: (memberId: string) => void;
}

const MemberList: React.FC<MemberListProps> = ({ members, onEdit, onDelete }) => {
  return (
    <div className="member-list">
      {members.map(member => (
        <MemberCard
          key={member.id}
          member={member}
          onEdit={() => onEdit(member.id)}
          onDelete={() => onDelete(member.id)}
        />
      ))}
    </div>
  );
};
```

### 2.4 Hooks 规范

- 自定义 Hooks 以 `use` 开头
- Hooks 返回值命名清晰
- 依赖项明确列出
- 避免在条件中调用 Hooks

**示例**
```typescript
// ✅ 推荐
interface UseFamilyTreeResult {
  familyTree: FamilyTree | null;
  loading: boolean;
  error: Error | null;
  refetch: () => Promise<void>;
}

function useFamilyTree(treeId: string): UseFamilyTreeResult {
  const [familyTree, setFamilyTree] = useState<FamilyTree | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchFamilyTree = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.getFamilyTree(treeId);
      setFamilyTree(data);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [treeId]);

  return { familyTree, loading, error, refetch: fetchFamilyTree };
}
```

---

## 三、代码审查规范

### 3.1 代码审查检查清单

**功能性检查**
- [ ] 功能是否按需求实现
- [ ] 是否有遗漏的边界情况
- [ ] 错误处理是否完善

**代码质量检查**
- [ ] 代码是否符合团队编码规范
- [ ] 命名是否清晰易懂
- [ ] 注释是否充分
- [ ] 是否有硬编码或魔法数字

**性能检查**
- [ ] 是否有不必要的循环嵌套
- [ ] 是否有不必要的数据库查询
- [ ] 是否有 N+1 查询问题
- [ ] 缓存使用是否合理

**安全检查**
- [ ] SQL 注入风险
- [ ] XSS 攻击风险
- [ ] CSRF 防护
- [ ] 敏感数据是否正确处理
- [ ] 权限检查是否完善

**测试检查**
- [ ] 是否有相应的单元测试
- [ ] 测试覆盖率是否达到要求
- [ ] 是否有边界情况测试

**文档检查**
- [ ] 是否有必要的 API 文档
- [ ] 代码注释是否清晰
- [ ] 是否有 README 或使用说明

**可维护性检查**
- [ ] 代码是否过于复杂（考虑拆分）
- [ ] 是否有重复代码
- [ ] 函数/类是否过长
- [ ] 是否遵循单一职责原则

### 3.2 代码审查流程

**Pull Request 流程**
1. 创建 Pull Request
2. 自动检查运行（lint、测试、覆盖率）
3. 人工代码审查（至少 1 人）
4. 根据反馈修改代码
5. 更新 PR 并再次审查
6. 审查通过后合并

**审查原则**
- 小步提交：每个 PR 只包含一个功能
- 及时响应：24 小时内响应审查意见
- 最小化讨论：面对面讨论复杂问题
- 质量重于速度：不为了快速合并而降低标准

---

## 三、测试执行规范 ⚠️

### 3.1 强制测试流程

**核心原则**：每开发完成一个模块必须做单元测试，单元测试成功之后再做下一个任务。

#### 3.1.1 后端模块测试流程（Python）

**开发顺序**：
```
1. 编写模块代码
   ├─ Model 层：backend/src/models/
   ├─ Service 层：backend/src/services/
   └─ API 层：backend/src/api/
   
2. 编写单元测试
   ├─ 测试 Model：backend/tests/unit/test_[module]_model.py
   ├─ 测试 Service：backend/tests/unit/test_[module]_service.py
   └─ 测试 API：backend/tests/unit/test_[module]_api.py
   
3. 运行单元测试
   └─ pytest tests/unit/test_[module].py -v
   
4. 检查覆盖率
   └─ pytest tests/unit/ --cov=src --cov-report=term-missing
   
5. 提交代码
   └─ git commit -m "feat: implement [module] with tests"
```

**测试要求**：
- ✅ **覆盖率目标**：
  - Model 层：80%
  - Service 层：75%
  - API 层：70%
  - Utils 层：80%
  
- ✅ **质量要求**：
  - 100% 测试通过（no failed, no xfailed）
  - 无测试跳过（no skipped）
  - 测试执行时间 < 30 秒（单模块）

- ✅ **进入下一个任务的条件**：
  - 所有单元测试必须通过
  - 覆盖率必须达到模块目标
  - 代码已提交到版本控制

#### 3.1.2 前端模块测试流程（React/TypeScript）

**开发顺序**：
```
1. 编写组件代码
   ├─ Component 层：frontend/src/components/
   ├─ Page 层：frontend/src/pages/
   └─ Hook/State 层：frontend/src/store/
   
2. 编写单元测试
   ├─ 测试 Component：frontend/tests/unit/test_[Component].test.tsx
   ├─ 测试 Hook：frontend/tests/unit/test_[hook].test.ts
   └─ 测试 Service：frontend/tests/unit/test_[service].test.ts
   
3. 运行单元测试
   └─ npm test -- tests/unit/test_[Component].test.tsx
   
4. 检查覆盖率
   └─ npm test -- --coverage --coverageReporters=term
   
5. 提交代码
   └─ git commit -m "feat: implement [Component] with tests"
```

**测试要求**：
- ✅ **覆盖率目标**：
  - Components 层：75%
  - Services 层：70%
  - Hooks 层：70%
  - Utils 层：80%
  
- ✅ **质量要求**：
  - 100% 测试通过（no failed, no xfailed）
  - 无测试跳过（no skipped）
  - 测试执行时间 < 30 秒（单模块）

- ✅ **进入下一个任务的条件**：
  - 所有单元测试必须通过
  - 覆盖率必须达到模块目标
  - 代码已提交到版本控制

### 3.2 测试门禁要求

#### 3.2.1 单元测试门禁

**阻止合并的严格条件**：
- ❌ 任意单元测试失败（failed tests）
- ❌ 存在测试跳过（skipped tests）
- ❌ 存在测试挂起（xfailed tests）
- ❌ 测试覆盖率低于模块目标 5% 以上
- ❌ CI/CD 单元测试流水线未通过

**覆盖率计算方式**：
```bash
# 后端覆盖率
pytest tests/unit/test_module.py --cov=src --cov-report=json

# 前端覆盖率
npm test -- --coverage --coverageReporters=json
```

#### 3.2.2 集成测试门禁

**触发条件**：
- 所有单元模块开发完成
- 所有单元测试通过
- 所有代码已提交到版本控制
- CI/CD 单元测试流水线通过

**集成测试通过标准**：
- ✅ 所有模块间接口测试通过
- ✅ 数据库事务正确回滚
- ✅ API 响应符合规范
- ✅ 无内存泄漏或资源未释放

**E2E 测试通过标准**：
- ✅ 所有用户旅程测试通过
- ✅ 跨浏览器兼容性验证
- ✅ 移动端响应式验证

#### 3.2.3 CI/CD 质量门禁

**自动化检查顺序**：
```
PR 创建
    │
    ├─> 并行运行：
    │   ├─ 代码质量检查（Ruff/Black/MyPy/ESLint/Prettier）
    │   ├─ 单元测试
    │   ├─ 安全扫描（Bandit/Safety）
    │   └─ SonarQube 分析
    │
    └─> 任意检查失败？
        ├─ 是 → ❌ 阻止合并
        └─ 否 → ⏳️ 等待人工审查
```

### 3.3 测试失败处理

#### 3.3.1 单元测试失败处理

```
单元测试失败
    │
    ├─> 是否逻辑错误？
    │   ├─ 是 → 修复代码，重新运行测试
    │   └─ 否 → 检查测试代码
    │
    └─> 是否测试代码错误？
        ├─ 是 → 修复测试代码，重新运行测试
        └─ 否 → 检查环境配置
```

**修复要求**：
- ✅ 修复后的测试必须通过
- ✅ 覆盖率不能下降
- ✅ 不能跳过测试修复

#### 3.3.2 集成测试失败处理

```
集成测试失败
    │
    ├─> 是否 API 接口变更？
    │   ├─ 是 → 更新 API 契约，修复集成测试
    │   └─ 否 → 检查环境配置
    │
    ├─> 是否数据库数据问题？
    │   ├─ 是 → 清理测试数据，修复 seed
    │   └─ 否 → 检查测试环境
    │
    └─> 是否并发/竞态条件？
        ├─ 是 → 添加锁或重试逻辑
        └─ 否 → 检查代码逻辑
```

### 3.4 禁止行为

**严格禁止的行为**：
- ❌ 在单元测试未通过时提交代码到主分支
- ❌ 在集成测试未通过时开始新模块开发
- ❌ 在测试覆盖率不达标时合并 PR
- ❌ 跳过测试以加快开发速度
- ❌ 使用 `pytest.skip` 或 `test.skip` 除非有正当理由
- ❌ 临时注释掉失败的测试

**正当理由示例**：
- ✅ 等待外部依赖修复（如第三方 API）
- ✅ 需要环境配置调整
- ✅ 已知的不影响功能的 bug

---

## 四、代码质量门禁

### 4.1 静态代码分析

**Python**
- Ruff + Black + MyPy + Pylint

**TypeScript**
- ESLint + Prettier

### 4.2 SonarQube 质量门禁

**覆盖率门禁**
- 新代码 >= 80%

**代码质量门禁**
- 代码重复率 <= 3.0%
- 代码质量评级 >= B
- 可靠性评级 >= A
- 安全性评级 >= A

### 4.3 复杂度控制

**最大行长度**: 100 字符
**最大函数参数**: 7 个
**最大本地变量**: 15 个
**最大分支数**: 12 个
**最大语句数**: 50 个
**圈复杂度限制**: 10
**继承深度限制**: 5

---

## 五、日志规范

### 5.1 日志级别

**DEBUG**: 详细的调试信息（仅开发环境）
**INFO**: 一般信息（生产环境）
**WARNING**: 警告信息（可能的问题）
**ERROR**: 错误信息（需要关注的错误）
**CRITICAL**: 严重错误（系统级问题）

### 5.2 结构化日志

**必需字段**
- `timestamp`: 时间戳
- `level`: 日志级别
- `service`: 服务名称
- `action`: 操作类型
- `user_id`: 用户 ID（如果有）
- `duration`: 耗时（毫秒）
- `error`: 错误信息

### 5.3 敏感数据处理

**脱敏规则**
- 邮箱：只保留用户名部分（`z***@example.com`）
- 手机号：只保留前 3 位（`138****8000`）
- 其他敏感字段：完全隐藏（`***`）

---

**文档更新日期**: 2026-04-10
**下次更新**: 根据实际使用情况动态调整

# 代码质量指南

本文档说明了项目的代码质量标准和最佳实践。

## 📏 代码风格标准

### Python（后端）

#### 命名规范

- **文件名**: 小写字母加下划线（`family_tree.py`, `member_service.py`）
- **类名**: 大驼峰命名（`FamilyTreeService`, `MemberService`）
- **函数/方法**: 小写字母加下划线（`create_member`, `get_family_tree`）
- **变量**: 小写字母加下划线（`user_id`, `family_tree_id`）
- **常量**: 全大写字母加下划线（`MAX_MEMBERS`, `DEFAULT_TIMEOUT`）

```python
# ✅ 好的命名
class FamilyTreeService:  # 类名
    async def get_family_tree(self, tree_id):  # 方法名
        member_count = len(members)  # 变量名

MAX_RETRIES = 3  # 常量名

# ❌ 不好的命名
class family_tree_service:  # 应该使用类名
    def GetFamilyTree(tree_id):  # 应该使用方法名
        MemberCount = len(members)  # 应该使用变量名
```

#### 类型提示

- 所有公共函数必须有类型提示
- 所有参数必须有类型注解
- 返回值必须正确标注
- 使用 `Optional` 表示可选值

```python
# ✅ 好的类型提示
from typing import List, Optional, Dict, Any

def get_members(
    tree_id: str,
    skip: int = 0,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """获取族谱成员列表"""
    return []

# ❌ 不好的类型提示
def get_members(tree_id, skip=0, limit=20):
    return []  # 缺少类型提示
```

#### 文档字符串

- 所有公共函数必须有docstring
- 使用Google风格或NumPy风格
- 包含参数说明
- 包含返回值说明
- 包含异常说明（如适用）

```python
# ✅ 好的docstring
def create_member(
    member_data: Dict[str, Any],
    family_tree_id: str,
) -> FamilyMember:
    """
    创建新的家族成员。

    Args:
        member_data: 成员数据字典
        family_tree_id: 族谱ID

    Returns:
        FamilyMember: 创建的成员对象

    Raises:
        ValidationError: 当成员数据验证失败时
    """
    pass

# ❌ 不好的docstring
def create_member(data, tree_id):
    """创建成员"""
    pass
```

### TypeScript（前端）

#### 命名规范

- **组件**: 大驼峰命名（`FamilyTreeView`, `AddMemberForm`）
- **函数/方法**: 小驼峰命名（`getFamilyTree`, `handleSubmit`）
- **变量**: 小驼峰命名（`userId`, `familyTreeId`）
- **常量**: 全大写字母加下划线（`MAX_RETRIES`, `API_BASE_URL`）
- **接口**: 大驼峰命名加`I`前缀（`IFamilyTreeService`）

```typescript
// ✅ 好的命名
interface IFamilyTreeService {
  getFamilyTree(treeId: string): Promise<FamilyTree>;
}

const getFamilyTree = async (treeId: string): Promise<FamilyTree> => {
  return await api.get(`/trees/${treeId}`);
};

const MAX_RETRIES = 3;

// ❌ 不好的命名
interface ifamily_tree_service {  // 应该大写开头
  get_family_tree(tree_id): string;  // 应该小驼峰
  return await api.get(`/trees/${tree_id}`);  // 应该小驼峰
};
```

#### 类型定义

- 使用明确的类型而不是`any`
- 优先使用`interface`而不是`type`
- 使用联合类型表示多种可能
- 使用字面量类型提高可读性

```typescript
// ✅ 好的类型
type Gender = 'male' | 'female' | 'other';
type Role = 'owner' | 'admin' | 'editor' | 'viewer';

interface Member {
  id: string;
  name: string;
  gender: Gender;
  role?: Role;
}

// ❌ 不好的类型
type Member = any;  // 太泛化
interface Member {
  id: string;
  name: string;
  data: any;  // 应该使用具体类型
}
```

## 🔒 静态代码分析工具

### 后端工具配置

#### Ruff（快速Linter）

```bash
# 运行Ruff检查
ruff check backend/src/

# 自动修复问题
ruff check backend/src/ --fix

# 检查特定文件
ruff check backend/src/services/*.py
```

**配置目标**（已在`pyproject.toml`中配置）:
- 行长度: 100字符
- 导入顺序: 按字母顺序
- 未使用变量: 报告
- 代码复杂度: 报告

#### Black（代码格式化）

```bash
# 检查格式
black --check backend/src/

# 自动格式化
black backend/src/

# 格式化特定文件
black backend/src/services/family_tree.py
```

**配置目标**:
- 行长度: 100字符
- 字符串引号: 双引号
- 空格: 4个空格缩进
- 函数/类定义: 2个空行

#### MyPy（类型检查）

```bash
# 运行MyPy检查
mypy backend/src/

# 严格模式
mypy backend/src/ --strict

# 检查特定文件
mypy backend/src/services/*.py
```

**配置目标**:
- Python版本: 3.11
- 返回类型注解: 必须标注
- 未使用导入: 报告
- 平台无关: 兼容性检查

### 前端工具配置

#### ESLint

```bash
# 运行ESLint检查
npm run lint

# 自动修复
npm run lint:fix

# 检查特定文件
npm run lint src/services/auth.ts
```

**配置目标**（已在`.eslintrc.json`中配置）:
- React规则: React hooks和最佳实践
- TypeScript规则: 类型安全
- 代码风格: 一致性检查
- 未使用变量: 报告

#### Prettier（代码格式化）

```bash
# 检查格式
npm run format:check

# 自动格式化
npm run format

# 格式化特定文件
npm run format src/components/FamilyTreeView.tsx
```

**配置目标**:
- 单引号: 使用单引号
- 分号: 行尾不加分号
- 缩进: 2个空格
- 换行: LF

## 🧪 代码审查检查清单

### 前提交前检查

- [ ] 代码通过所有Linter检查（Ruff/Black/MyPy/ESLint）
- [ ] 代码通过所有格式化检查（Black/Prettier）
- [ ] 单元测试通过且覆盖率达到标
- [ ] 类型检查通过（MyPy/TypeScript）
- [ ] 没有调试代码（`console.log`, `print`, `pdb`）
- [ ] 没有TODO注释（或者有对应的issue跟踪）
- [ ] 没有硬编码的配置值
- [ ] 敏感信息不包含在代码中
- [ ] 所有函数/方法有docstring

### 代码质量标准

#### 可读性

- **函数长度**: 不超过50行
- **参数数量**: 不超过5个
- **嵌套深度**: 不超过4层
- **圈复杂度**: 不超过10
- **类大小**: 不超过300行

#### 可维护性

- **单一职责**: 每个函数只做一件事
- **开闭原则**: 对扩展开放，对修改关闭
- **依赖倒置**: 依赖抽象而不是具体实现
- **接口隔离**: 接口与实现分离

#### 性能

- **避免N+1查询**: 循环中避免重复查询
- **使用缓存**: 热数据使用缓存
- **懒加载**: 大数据集分页或懒加载
- **异步操作**: I/O密集型操作使用异步

#### 安全性

- **输入验证**: 所有用户输入必须验证
- **SQL注入防护**: 使用参数化查询
- **XSS防护**: 用户输入进行转义
- **认证授权**: 敏感操作需要权限检查

## 📊 代码质量指标

### 后端指标

```bash
# 查看代码复杂度
radon cc backend/src/ --json

# 查看代码重复
radon mi backend/src/ --json

# 运行质量检查
ruff check backend/src/ --output-format=json
mypy backend/src/ --json-report=json
```

### 前端指标

```bash
# 查看包大小
npm run build
ls -lh dist/

# 查看打包分析
npm run build -- --analyze

# 检查依赖树
npm run build -- --report=bundled
```

## 🔄 CI/CD质量门禁

### 后端

```yaml
# .gitlab-ci.yml
test:backend:
  script:
    - ruff check backend/src/
    - black --check backend/src/
    - mypy backend/src/
    - pytest --cov=src --cov-fail-under=70
  rules:
    - exists:  # 必须通过所有检查
```

### 前端

```yaml
# .gitlab-ci.yml
test:frontend:
  script:
    - npm run lint
    - npm run type-check
    - npm run test:coverage
  rules:
    - exists:
```

## 📚 持续改进

### 每周检查

1. 运行代码质量工具并修复问题
2. 更新依赖包到最新版本
3. 审查并优化慢查询或大函数
4. 清理未使用的代码和导入
5. 更新文档和注释

### 每月检查

1. 审查技术债务列表并优先处理
2. 运行安全扫描和依赖审计
3. 优化数据库查询和索引
4. 审查并改进错误处理
5. 更新编码规范文档

## 📖 参考资料

- [Python PEP 8](https://pep8.org/)
- [Python类型提示](https://docs.python.org/3/library/typing.html)
- [Google Python风格指南](https://google.github.io/styleguide/pyguide.html)
- [TypeScript编码规范](https://www.typescriptlang.org/docs/handbookdeclaration/intro-and-interfaces)
- [React最佳实践](https://react.dev/learn/thinking-in-react/)
- [ESLint规则](https://eslint.org/docs/rules/)
- [Prettier选项](https://prettier.io/docs/en/options.html)

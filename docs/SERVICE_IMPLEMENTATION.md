# 服务层实现指南

本文档提供了服务层TODO项的详细实现指南。

## 📋 需要实现的服务

- `backend/src/services/family_tree.py` - 族谱服务
- `backend/src/services/member.py` - 成员服务
- `backend/src/services/join_request.py` - 加入请求服务
- `backend/src/services/permissions.py` - 权限服务
- `backend/src/services/export.py` - 导出服务
- `backend/src/services/visualization.py` - 可视化服务

## 🔧 实现策略

### 阶段1: 数据库连接设置

```python
# backend/src/db/session.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, AsyncSessionLocal
from backend.src.config.settings import settings

# 创建异步引擎
engine = create_async_engine(str(settings.DATABASE_URL))

# 创建会话工厂
async_session_factory = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# 依赖注入
async def get_db_session() -> AsyncSession:
    """获取数据库会话"""
    async with async_session_factory() as session:
        yield session
```

### 阶段2: FamilyTreeService 实现

```python
# backend/src/services/family_tree.py
from backend.src.db.session import get_db_session
from backend.src.models.family_tree import FamilyTree

class FamilyTreeService:
    """族谱服务实现"""

    @staticmethod
    async def create_family_tree(
        name: str,
        family_name: str,
        owner_id: str,
        description: Optional[str] = None,
        privacy_level: str = "private",
    ) -> FamilyTree:
        """
        创建新的族谱
        """
        async with get_db_session() as db:
            # 创建族谱对象
            family_tree = FamilyTree(
                name=name,
                family_name=family_name,
                owner_id=owner_id,
                description=description,
                privacy_level=privacy_level,
            )
            
            # 添加到数据库
            db.add(family_tree)
            await db.commit()
            await db.refresh(family_tree)
            
            logger.info(f"Created family tree: {name} by user {owner_id}")
            return family_tree

    @staticmethod
    async def get_family_tree(
        family_tree_id: str,
        user_id: str,
    ) -> Optional[FamilyTree]:
        """
        获取族谱信息并验证权限
        """
        async with get_db_session() as db:
            # 查询族谱
            result = await db.execute(
                select(FamilyTree).where(FamilyTree.id == family_tree_id)
            )
            family_tree = result.scalar_one_or_none()
            
            # 验证用户权限
            if family_tree and family_tree.owner_id != user_id:
                # 检查用户是否有其他权限（如编辑者）
                from backend.src.services.permissions import PermissionService
                has_permission = await PermissionService.check_permission(
                    user_id, family_tree_id, "read"
                )
                if not has_permission:
                    raise PermissionError("No access to this family tree")
            
            logger.debug(f"Retrieved family tree: {family_tree_id}")
            return family_tree

    @staticmethod
    async def update_family_tree(
        family_tree_id: str,
        user_id: str,
        **updates,
    ) -> Optional[FamilyTree]:
        """
        更新族谱信息
        """
        async with get_db_session() as db:
            # 获取族谱
            result = await db.execute(
                select(FamilyTree).where(FamilyTree.id == family_tree_id)
            )
            family_tree = result.scalar_one_or_none()
            
            # 验证权限
            if family_tree.owner_id != user_id:
                # 检查编辑权限
                has_edit_permission = await PermissionService.check_permission(
                    user_id, family_tree_id, "write"
                )
                if not has_edit_permission:
                    raise PermissionError("No permission to edit this family tree")
            
            # 更新字段
            for key, value in updates.items():
                if hasattr(family_tree, key):
                    setattr(family_tree, key, value)
            
            # 更新时间戳
            family_tree.updated_at = datetime.utcnow()
            
            # 添加审计日志
            from backend.src.models.audit_log import AuditLog
            audit_log = AuditLog(
                action=AuditAction.UPDATE,
                resource_type="family_tree",
                resource_id=family_tree_id,
                user_id=user_id,
                details=f"Updated: {list(updates.keys())}",
            )
            db.add(audit_log)
            
            await db.commit()
            logger.info(f"Updated family tree: {family_tree_id}")
            return family_tree
```

### 阶段3: MemberService 实现

```python
# backend/src/services/member.py
from backend.src.db.session import get_db_session
from backend.src.models.family_member import FamilyMember

class MemberService:
    """成员服务实现"""

    @staticmethod
    async def create_member(
        family_tree_id: str,
        user_id: str,
        member_data: Dict[str, Any],
    ) -> FamilyMember:
        """
        创建新的家族成员
        """
        async with get_db_session() as db:
            # 创建成员对象
            member = FamilyMember(
                family_tree_id=family_tree_id,
                **member_data,
            )
            
            # 添加到数据库
            db.add(member)
            await db.commit()
            await db.refresh(member)
            
            # 添加审计日志
            from backend.src.models.audit_log import AuditLog
            audit_log = AuditLog(
                action=AuditAction.CREATE,
                resource_type="member",
                resource_id=member.id,
                user_id=user_id,
                details=f"Created member: {member_data.get('name')}",
            )
            db.add(audit_log)
            
            logger.info(f"Created member: {member.id}")
            return member

    @staticmethod
    async def get_members_for_family_tree(
        family_tree_id: str,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> List[FamilyMember]:
        """
        获取族谱成员列表（分页）
        """
        async with get_db_session() as db:
            # 构建查询
            query = (
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date.desc())
                .offset(skip)
                .limit(limit)
            )
            
            result = await db.execute(query)
            members = result.scalars().all()
            
            logger.debug(f"Retrieved {len(members)} members for family tree {family_tree_id}")
            return members
```

### 阶段4: 缓存集成

```python
# backend/src/services/cache_service.py
from typing import Optional, Any
import redis.asyncio as redis
from backend.src.config.settings import settings

class CacheService:
    """缓存服务实现"""
    
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL)
    
    async def get(self, key: str) -> Optional[Any]:
        """从缓存获取数据"""
        try:
            data = await self.redis_client.get(key)
            if data:
                return await data.decode('utf-8')
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        """设置缓存数据"""
        try:
            await self.redis_client.set(
                key=key,
                value=value if isinstance(value, str) else str(value),
                ex=ttl
            )
            logger.debug(f"Cache set: {key}")
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    async def invalidate(self, key: str):
        """使缓存失效"""
        try:
            await self.redis_client.delete(key)
            logger.debug(f"Cache invalidated: {key}")
        except Exception as e:
            logger.error(f"Cache invalidate error: {e}")
```

## 📋 实施检查清单

### 数据库操作
- [ ] 创建数据库会话管理
- [ ] 实现所有CRUD操作
- [ ] 添加事务管理
- [ ] 实现批量操作支持

### 业务逻辑
- [ ] 实现权限检查
- [ ] 实现关系验证
- [ ] 实现数据完整性检查
- [ ] 添加输入验证

### 缓存集成
- [ ] 创建缓存服务类
- [ ] 实现缓存装饰器
- [ ] 添加缓存失效策略
- [ ] 配置缓存键命名

### 审计日志
- [ ] 集成到所有写操作
- [ ] 记录用户ID和操作类型
- [ ] 记录详细的变化数据
- [ ] 添加错误日志

### 错误处理
- [ ] 实现统一错误处理
- [ ] 添加重试机制
- [ ] 实现降级策略
- [ ] 添加详细的错误消息

## 🔧 实施步骤

### 步骤1: 准备工作（1天）
1. 创建数据库会话管理
2. 创建基础工具函数
3. 准备环境变量

### 步骤2: 核心服务实现（3-4天）
1. 实现 FamilyTreeService 所有方法
2. 实现 MemberService 所有方法
3. 实现基础权限检查
4. 添加缓存装饰器

### 步骤3: 高级服务实现（2-3天）
1. 实现完整的权限服务
2. 实现加入请求服务
3. 实现导出服务
4. 实现可视化服务

### 步骤4: 测试和优化（1-2天）
1. 编写单元测试
2. 运行测试并修复
3. 性能优化
4. 文档更新

## 📊 预估工作量

| 任务 | 预估时间 | 优先级 |
|------|---------|--------|
| 数据库会话 | 0.5天 | P0 |
| FamilyTreeService | 1天 | P0 |
| MemberService | 1天 | P0 |
| 缓存集成 | 0.5天 | P1 |
| 权限服务 | 1天 | P1 |
| 其他服务 | 1-2天 | P1 |
| 测试和优化 | 1-2天 | P0 |

**总计**: 6-7天

## ⚠️ 注意事项

1. **数据库迁移**: 确保运行 Alembic 迁移
2. **环境变量**: 配置生产环境变量
3. **备份**: 在修改前备份数据库
4. **测试**: 每个服务实现后运行测试
5. **渐进实现**: 可以按服务逐步实现，不需要一次性完成所有

## 🎯 成功标准

完成服务层实现后，项目将达到以下标准：

- ✅ 所有服务都有实际数据库操作
- ✅ 所有写操作都有审计日志
- ✅ 权限检查集成到所有API
- ✅ 缓存系统正常工作
- ✅ 错误处理统一且完善
- ✅ 测试覆盖率达到70%+
- ✅ 代码质量检查通过
- ✅ 生产环境准备就绪

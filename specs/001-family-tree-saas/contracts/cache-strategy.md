# 缓存策略设计：多家族族谱 SaaS 平台

**日期**: 2026-04-10 | **版本**: v1.0
**评审依据**: 资深架构师评审建议

## 设计目标

1. **提升性能**: 减少数据库查询，降低响应时间
2. **减轻负载**: 减少数据库压力，提高系统吞吐量
3. **保证一致性**: 缓存失效策略合理，避免脏数据
4. **可监控**: 缓存命中率可观测，便于优化
5. **高可用**: 缓存故障时有降级方案

## 缓存架构

### 多级缓存策略

```
L1: 应用内存缓存（本地）
    ├─ FastAPI LocalCache (LRU, 1分钟过期)
    ├─ React Query Cache (查询去重, 5分钟过期)
    └─ Zustand Store (UI状态, 组件卸载时失效)

L2: Redis缓存（分布式）
    ├─ 族谱基本信息 (30分钟过期)
    ├─ 族谱成员列表 (30分钟过期)
    ├─ 用户权限 (1小时过期)
    ├─ 可视化数据 (30分钟过期)
    └─ 搜索结果 (10分钟过期)

L3: 数据库（持久化）
    └─ PostgreSQL (唯一数据源)
```

### 降级策略

```
Redis 不可用 → 跳过 L2，直接查 L3
应用内存缓存不可用 → 直接查 L3

降级监控:
- 监控 L2 (Redis) 可用性
- 记录降级事件
- 触发告警（Redis 不可用 > 5分钟）
```

## 缓存键设计

### 键命名规范

```python
CACHE_KEY_PREFIX = "ft"  # familytree

# 族谱相关
FAMILY_TREE = f"{CACHE_KEY_PREFIX}:tree:{{tree_id}}"
FAMILY_TREE_MEMBERS = f"{CACHE_KEY_PREFIX}:ft:{{tree_id}}:members"
FAMILY_TREE_MEMBERS_COUNT = f"{CACHE_KEY_PREFIX}:ft:{{tree_id}}:count"
FAMILY_TREE_SETTINGS = f"{CACHE_KEY_PREFIX}:ft:{{tree_id}}:settings"

# 成员相关
MEMBER_DETAIL = f"{CACHE_KEY_PREFIX}:member:{{member_id}}"
MEMBER_CHILDREN = f"{CACHE_KEY_PREFIX}:member:{{member_id}}:children"
MEMBER_PARENTS = f"{CACHE_KEY_PREFIX}:member:{{member_id}}:parents"

# 可视化相关
VISUALIZATION_DATA = f"{CACHE_KEY_PREFIX}:vis:{{tree_id}}:{{format}}:{{root_id}}"

# 用户相关
USER_PERMISSIONS = f"{CACHE_KEY_PREFIX}:user:{{user_id}}:permissions"
USER_FAMILY_TREES = f"{CACHE_KEY_PREFIX}:user:{{user_id}}:trees"

# 搜索相关
SEARCH_RESULTS = f"{CACHE_KEY_PREFIX}:search:{{query_hash}}"
```

### 键的版本控制

为避免缓存雪崩（大量缓存同时失效），为键添加版本号：

```python
# 版本化键
VERSIONED_FAMILY_TREE = f"{FAMILY_TREE}:v{{cache_version}}"

# 版本生成策略
def get_cache_version(tree_id: str) -> str:
    """
    生成版本号，使键具有随机性
    - 固定前缀 + 版本号（基于时间的分钟级）
    - 防止同时失效
    """
    import time
    import hashlib

    # 基于当前时间（分钟级）和树ID生成版本
    time_prefix = int(time.time() // 60)  # 每分钟变化
    hash_suffix = hashlib.md5(f"{tree_id}:{time_prefix}").hexdigest()[:8]

    return f"{time_prefix}:{hash_suffix}"
```

## 缓存失效策略

### 主动失效（事件驱动）

```python
# 失效事件映射
INVALIDATION_EVENTS = {
    # 族谱相关
    "family_tree.created": ["invalidate_family_tree_cache"],

    "family_tree.updated": ["invalidate_family_tree_cache",
                            "invalidate_family_tree_members_cache"],

    "family_tree.deleted": ["invalidate_all_tree_cache"],

    # 成员相关
    "member.created": ["invalidate_family_tree_members_cache",
                        "invalidate_visualization_cache"],

    "member.updated": ["invalidate_member_detail_cache",
                        "invalidate_family_tree_members_cache",
                        "invalidate_visualization_cache"],

    "member.deleted": ["invalidate_member_detail_cache",
                        "invalidate_family_tree_members_cache",
                        "invalidate_visualization_cache"],

    # 关系相关
    "relationship.created": ["invalidate_visualization_cache",
                           "invalidate_member_detail_cache"],

    "relationship.updated": ["invalidate_visualization_cache",
                           "invalidate_member_detail_cache"],

    "relationship.deleted": ["invalidate_visualization_cache",
                           "invalidate_member_detail_cache"],

    # 用户权限相关
    "user_role.changed": ["invalidate_user_permissions_cache"],
}

# 失效函数
class CacheInvalidator:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def invalidate_family_tree_cache(self, tree_id: str):
        """失效族谱相关缓存"""
        keys = [
            f"ft:tree:{tree_id}",
            f"ft:{tree_id}:members",
            f"ft:{tree_id}:count",
            f"ft:{tree_id}:settings",
            f"vis:{tree_id}:*",  # 通配符删除所有可视化缓存
        ]
        await self.redis.delete(*keys)

    async def invalidate_member_detail_cache(self, member_id: str):
        """失效成员详情缓存"""
        keys = [
            f"ft:member:{member_id}",
            f"ft:member:{member_id}:children",
            f"ft:member:{member_id}:parents",
        ]
        await self.redis.delete(*keys)

    async def invalidate_visualization_cache(self, tree_id: str, format: str = "*"):
        """失效可视化缓存"""
        keys = [f"ft:vis:{tree_id}:{format}"]
        await self.redis.delete(*keys)

    async def invalidate_user_permissions_cache(self, user_id: str):
        """失效用户权限缓存"""
        keys = [f"ft:user:{user_id}:permissions"]
        await self.redis.delete(*keys)

    async def invalidate_all_tree_cache(self):
        """失效族谱所有缓存（危险操作）"""
        pattern = f"ft:*"  # 匹配所有族谱缓存
        # Redis不支持通配符删除，需要用SCAN
        cursor = 0
        while cursor != 0:
            cursor, keys = await self.redis.scan(cursor, match=pattern, count=100)
            if keys:
                await self.redis.delete(*keys)
            cursor = cursor
```

### 被动失效（TTL）

```python
# TTL 策略
CACHE_TTL = {
    # 短期缓存（变化频繁）
    "member_detail": 300,  # 5分钟

    # 中期缓存（变化中等）
    "family_tree": 1800,  # 30分钟
    "family_tree_members": 1800,  # 30分钟
    "visualization_data": 1800,  # 30分钟
    "search_results": 600,  # 10分钟

    # 长期缓存（变化较少）
    "user_permissions": 3600,  # 1小时
}

# 滑动过期（Sliding Expiration）
# 适用于访问频率高的数据
def cache_with_sliding_ttl(key: str, value: any, ttl: int):
    """
    每次访问时重置TTL，活跃数据不会过期
    """
    cache.set(key, value, ttl=ttl)
    # 下次访问时重新设置TTL
```

## 缓存实现

### FastAPI 集成

```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache

# Redis 缓存后端配置
cache_backend = RedisBackend(
    redis_url="redis://localhost:6379/0",
    prefix="ft:",
    encoding="utf-8"
)

# 族谱详情缓存（30分钟）
@cache(expire=1800, key_builder=lambda kwargs: f"tree:{kwargs['tree_id']}")
async def get_family_tree(tree_id: str, db: Session = Depends(get_db)):
    """
    获取族谱详情（带缓存）
    """
    family_tree = db.query(FamilyTree).filter(FamilyTree.id == tree_id).first()

    # 序列化响应
    return serialize_family_tree(family_tree)

# 成员列表缓存（30分钟）
@cache(expire=1800, key_builder=lambda kwargs: f"members:{kwargs['tree_id']}")
async def get_family_tree_members(
    tree_id: str,
    page: int = 1,
    page_size: int = 20,
    generation: int = None,
    db: Session = Depends(get_db)
):
    """
    获取族谱成员列表（带缓存）
    """
    query = db.query(FamilyMember).filter(FamilyMember.family_tree_id == tree_id)

    if generation:
        query = query.filter(FamilyMember.generation == generation)

    total = query.count()
    members = query.offset((page - 1) * page_size).limit(page_size).all()

    return serialize_members(members, page, page_size, total)

# 缓存更新装饰器（写透）
def invalidate_cache_on_success(event_type: str):
    """
    装饰器：操作成功后使缓存失效
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)

            # 操作成功后使缓存失效
            if result.get("success"):
                await invalidator.handle_event(event_type, *args, **kwargs)

            return result
        return wrapper
    return decorator

# 使用示例
@invalidate_cache_on_success("member.created")
async def create_member(member_data: dict, db: Session):
    # 创建成员
    member = FamilyMember(**member_data)
    db.add(member)
    db.commit()

    return {"success": True, "data": serialize_member(member)}
```

### React Query 集成（前端）

```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';

// 族谱详情查询（自动缓存）
export function useFamilyTree(treeId: string) {
  return useQuery({
    queryKey: ['familyTree', treeId],
    queryFn: () => api.getFamilyTree(treeId),
    staleTime: 5 * 60 * 1000,  // 5分钟内数据视为新鲜
    cacheTime: 30 * 60 * 1000,  // 30分钟后失效
  });
}

// 成员列表查询（自动缓存）
export function useFamilyTreeMembers(treeId: string, params: QueryParams) {
  return useQuery({
    queryKey: ['familyTreeMembers', treeId, params],
    queryFn: () => api.getFamilyTreeMembers(treeId, params),
    staleTime: 5 * 60 * 1000,
    cacheTime: 30 * 60 * 1000,
  });
}

// 操作成功后使缓存失效
export function useCreateMember() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data) => api.createMember(data),
    onSuccess: (data, variables) => {
      // 使相关缓存失效
      queryClient.invalidateQueries({
        queryKey: ['familyTreeMembers', variables.familyTreeId]
      });
      queryClient.invalidateQueries({
        queryKey: ['familyTree', variables.familyTreeId]
      });
    },
  });
}
```

## 缓存预热策略

### 预热触发场景

```python
class CacheWarmer:
    def __init__(self, redis_client, db_session):
        self.redis = redis_client
        self.db = db_session

    async def warmup_on_family_tree_access(self, tree_id: str):
        """
        用户访问族谱时预热相关缓存
        """
        # 异步预热，不阻塞当前请求
        asyncio.create_task(self._warmup_family_tree(tree_id))

    async def _warmup_family_tree(self, tree_id: str):
        try:
            # 1. 预热族谱基本信息
            await self._warmup_family_tree_basic(tree_id)

            # 2. 预热族谱成员列表（分批）
            await self._warmup_family_tree_members(tree_id)

            # 3. 预热可视化数据（常用格式）
            await self._warmup_visualization(tree_id, "hierarchical")

        except Exception as e:
            # 预热失败不影响主流程
            logger.warning(f"Cache warmup failed for tree {tree_id}: {e}")

    async def _warmup_family_tree_basic(self, tree_id: str):
        """
        预热族谱基本信息
        """
        # 从数据库查询
        family_tree = self.db.query(FamilyTree).filter(
            FamilyTree.id == tree_id
        ).first()

        if family_tree:
            # 写入Redis
            await self.redis.setex(
                f"ft:tree:{tree_id}",
                serialize_family_tree(family_tree),
                1800  # 30分钟
            )
            logger.info(f"Warmed up cache for family tree {tree_id}")

    async def _warmup_family_tree_members(self, tree_id: str):
        """
        预热族谱成员列表（分批）
        """
        batch_size = 50
        total_members = self.db.query(FamilyMember).filter(
            FamilyMember.family_tree_id == tree_id,
            FamilyMember.deleted_at.is_(None)
        ).count()

        # 分批预热
        for offset in range(0, total_members, batch_size):
            members = self.db.query(FamilyMember).filter(
                FamilyMember.family_tree_id == tree_id,
                FamilyMember.deleted_at.is_(None)
            ).offset(offset).limit(batch_size).all()

            # 写入Redis（分页缓存）
            page = offset // batch_size + 1
            await self.redis.setex(
                f"ft:{tree_id}:members:page:{page}",
                serialize_members(members),
                1800
            )

        logger.info(f"Warmed up {total_members} members for tree {tree_id}")

    async def _warmup_visualization(self, tree_id: str, format: str):
        """
        预热可视化数据
        """
        # 生成可视化数据
        viz_data = await generate_visualization_data(tree_id, format)

        # 写入Redis
        await self.redis.setex(
            f"ft:vis:{tree_id}:{format}",
            viz_data,
            1800
        )
```

## 缓存监控

### 指标收集

```python
from prometheus_client import Counter, Histogram, Gauge

# 缓存命中率
cache_hit_counter = Counter(
    'cache_hit_total',
    'Total cache hits',
    ['cache_level', 'cache_type']
)

cache_miss_counter = Counter(
    'cache_miss_total',
    'Total cache misses',
    ['cache_level', 'cache_type']
)

# 缓存操作时间
cache_operation_duration = Histogram(
    'cache_operation_duration_seconds',
    'Time spent on cache operations',
    ['operation', 'cache_level']
)

# 缓存大小
cache_size_gauge = Gauge(
    'cache_size_bytes',
    'Current cache size',
    ['cache_level', 'cache_type']
)

# 缓存键数量
cache_keys_count_gauge = Gauge(
    'cache_keys_count',
    'Number of keys in cache',
    ['cache_level']
)
```

### 监控使用

```python
class MonitoredCache:
    def __init__(self, cache_backend):
        self.cache = cache_backend

    async def get(self, key: str, level: str = "L2"):
        start_time = time.time()

        # 尝试从缓存获取
        value = await self.cache.get(key)

        duration = time.time() - start_time

        # 记录指标
        if value is not None:
            cache_hit_counter.labels(cache_level=level).inc()
        else:
            cache_miss_counter.labels(cache_level=level).inc()

        cache_operation_duration.labels(
            operation="get", cache_level=level
        ).observe(duration)

        return value

    async def set(self, key: str, value: any, ttl: int, level: str = "L2"):
        start_time = time.time()

        # 设置缓存
        await self.cache.set(key, value, ttl)

        duration = time.time() - start_time

        # 记录指标
        cache_operation_duration.labels(
            operation="set", cache_level=level
        ).observe(duration)

        # 更新缓存大小
        cache_size_gauge.labels(
            cache_level=level,
            cache_type=type(value).__name__
        ).set(len(str(value)))
```

### 监控仪表板

```python
# Prometheus 查询
# 缓存命中率
rate(cache_hit_total{cache_level="L2"}[5m]) /
  (rate(cache_hit_total{cache_level="L2"}[5m]) + rate(cache_miss_total{cache_level="L2"}[5m]))

# 缓存操作延迟
histogram_quantile(0.99, rate(cache_operation_duration_seconds{cache_level="L2"}[5m]))

# Grafana 仪表板配置（建议）
- 缓存命中率面板（按缓存级别、缓存类型分组）
- 缓存操作延迟面板（P50、P95、P99）
- 缓存大小趋势面板
- 缓存键数量面板
- 失效事件面板
```

## 性能优化策略

### 数据库查询优化

```sql
-- 1. 避免N+1查询问题
-- 优化前（每个成员一次查询）
SELECT * FROM family_tree_members WHERE id = ?
SELECT * FROM family_tree_member_relationships WHERE from_member_id = ?
SELECT * FROM family_tree_member_relationships WHERE to_member_id = ?
-- 总计3次查询

-- 优化后（使用JOIN一次查询）
SELECT
    m.*,
    jsonb_agg(
        jsonb_build_object(
            'relationship_type', r.relationship_type_id,
            'related_member_id',
                CASE
                    WHEN r.from_member_id = m.id THEN r.to_member_id
                    ELSE r.from_member_id
                END
        )
    ) as relationships
FROM family_tree_members m
LEFT JOIN family_tree_member_relationships r
    ON (m.id = r.from_member_id OR m.id = r.to_member_id)
WHERE m.id = ?
GROUP BY m.id;
-- 总计1次查询

-- 2. 使用物化视图缓存常用查询
CREATE MATERIALIZED VIEW active_family_tree_members AS
SELECT id, name, generation, family_tree_id
FROM family_tree_members
WHERE deleted_at IS NULL;

-- 刷新物化视图（后台任务）
REFRESH MATERIALIZED VIEW active_family_tree_members;

-- 3. 预聚合常用统计
-- 族谱成员数量统计
CREATE MATERIALIZED VIEW family_tree_stats AS
SELECT
    family_tree_id,
    COUNT(*) as total_members,
    COUNT(*) FILTER (WHERE gender = 'male') as male_count,
    COUNT(*) FILTER (WHERE gender = 'female') as female_count,
    MAX(generation) as max_generation,
    MIN(generation) as min_generation
FROM family_tree_members
WHERE deleted_at IS NULL
GROUP BY family_tree_id;
```

### 大族谱处理策略

```python
class LargeFamilyTreeHandler:
    """
    大族谱（>1000成员）处理策略
    """

    def __init__(self, threshold: int = 1000):
        self.threshold = threshold

    def handle_large_tree(self, tree_id: str) -> dict:
        """
        处理大族谱查询
        """
        member_count = self.get_member_count(tree_id)

        if member_count <= self.threshold:
            # 小族谱：正常查询
            return self.query_small_tree(tree_id)
        else:
            # 大族谱：分批查询 + 懒加载
            return self.query_large_tree(tree_id)

    def query_small_tree(self, tree_id: str) -> dict:
        """
        小族谱：一次性查询所有数据
        """
        members = self.db.query(FamilyMember).filter(
            FamilyMember.family_tree_id == tree_id,
            FamilyMember.deleted_at.is_(None)
        ).all()

        return {
            "members": serialize_members(members),
            "load_strategy": "full"
        }

    def query_large_tree(self, tree_id: str) -> dict:
        """
        大族谱：分批查询 + 懒加载
        """
        # 只查询根节点
        root_members = self.db.query(FamilyMember).filter(
            FamilyTree.id == tree_id,
            FamilyMember.generation == 1,  # 第一代
            FamilyMember.deleted_at.is_(None)
        ).all()

        # 返回分页信息和根节点
        return {
            "members": serialize_members(root_members),
            "load_strategy": "lazy",
            "batch_size": 50,
            "total_count": self.get_member_count(tree_id)
        }
```

## 最佳实践

### DO（推荐做法）

1. **合理设置TTL**
   - 短期缓存：5-10分钟
   - 中期缓存：30-60分钟
   - 长期缓存：1-2小时

2. **主动失效 + TTL**
   - 主动失效：数据变化时立即失效
   - TTL：作为保底，防止失效失败导致脏数据

3. **版本化缓存键**
   - 防止缓存雪崩
   - 增加键的随机性

4. **监控缓存效果**
   - 缓存命中率应 > 70%
   - 缓存操作延迟应 < 10ms
   - 定期分析未命中的原因

5. **预热关键数据**
   - 用户登录时预热用户族谱列表
   - 访问族谱时预热基本信息和成员列表
   - 异步预热，不阻塞主流程

### DON'T（避免做法）

1. **不要缓存实时性要求高的数据**
   - 不要缓存未审核的加入请求
   - 不要缓存当前导出任务状态

2. **不要无限期TTL**
   - 最多2小时
   - 长TTL会增加脏数据风险

3. **不要忽略缓存失效**
   - 必须在数据变更时使缓存失效
   - 不要只依赖TTL失效

4. **不要过度缓存**
   - 不要缓存很少访问的数据
   - 不要缓存计算成本高的数据（如复杂可视化）

## 性能目标

| 指标 | 目标值 | 监控方法 |
|--------|----------|----------|
| L1 缓存命中率 | > 80% | 应用内监控 |
| L2 缓存命中率 | > 70% | Prometheus |
| 缓存操作延迟 | < 10ms (P95) | Prometheus |
| 族谱详情查询 | < 100ms (P95, 带缓存) | APM |
| 成员列表查询 | < 200ms (P95, 带缓存) | APM |

## 下一步行动

1. ✅ 缓存策略文档完成
2. ⏭️ 实现多级缓存架构
3. ⏭️ 集成监控指标
4. ⏭️ 配置缓存预热策略
5. ⏭️ 建立缓存命中率告警（< 60% 触发）

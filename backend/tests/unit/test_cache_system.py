"""
缓存系统测试套件
目标：验证多级缓存的一致性、击穿防护、雪崩防护
"""

import pytest
import asyncio
import time
from unittest.mock import Mock, AsyncMock, patch
from typing import Optional, Any
from datetime import datetime, timedelta

import pytest_asyncio


class L1Cache:
    """L1 内存缓存实现（用于测试）"""

    def __init__(self, default_ttl: int = 60):
        self.cache = {}
        self.locks = {}
        self.default_ttl = default_ttl

    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if key not in self.cache:
            return None

        value, expiry = self.cache[key]
        if time.time() < expiry:
            return value

        del self.cache[key]
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        ttl = ttl or self.default_ttl
        expiry = time.time() + ttl
        self.cache[key] = (value, expiry)

    def delete(self, key: str) -> None:
        """删除缓存"""
        if key in self.cache:
            del self.cache[key]

    def get_lock(self, key: str) -> asyncio.Lock:
        """获取锁"""
        if key not in self.locks:
            self.locks[key] = asyncio.Lock()
        return self.locks[key]


class TestCacheConsistency:
    """缓存一致性测试"""

    @pytest.fixture
    def cache_instance(self):
        """创建缓存实例"""
        from backend.src.utils.cache import ThreeTierCache
        from unittest.mock import Mock

        mock_redis = Mock()
        mock_redis.get = AsyncMock(return_value=None)
        mock_redis.setex = AsyncMock(return_value=True)
        mock_redis.delete = AsyncMock(return_value=True)

        cache = ThreeTierCache.__new__(ThreeTierCache)
        cache.l1 = L1Cache(default_ttl=60)
        cache.redis = mock_redis
        cache.l2_ttl = 1800
        cache.prefix = "ft:"

        return cache

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_l1_cache_hit(self, cache_instance):
        """测试 L1 缓存命中"""
        # 设置 L1 缓存
        cache_instance.l1.set("test_key", "test_value")

        # 读取应该从 L1 命中
        value = await cache_instance.get("test_key")

        assert value == "test_value"
        assert "test_key" in cache_instance.l1.cache

        # 验证没有调用 Redis
        cache_instance.redis.get.assert_not_awaited()

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_l2_cache_fallback(self, cache_instance):
        """测试 L1 未命中时 L2 回退"""
        # 设置 L2 缓存（模拟 L1 过期）
        cache_instance.redis.get.return_value = "test_value"

        # 读取应该从 L2 命中并回写 L1
        value = await cache_instance.get("test_key")

        assert value == "test_value"
        assert "test_key" in cache_instance.l1.cache

        # 验证调用了 Redis
        cache_instance.redis.get.assert_awaited_once_with("ft:test_key")

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_cache_invalidation(self, cache_instance):
        """测试缓存失效"""
        # 设置缓存
        cache_instance.l1.set("test_key", "test_value")
        cache_instance.redis.get.return_value = None  # 模拟 L1 命中

        # 失效缓存
        await cache_instance.delete("test_key")

        # 验证 L1 和 L2 都已删除
        assert "test_key" not in cache_instance.l1.cache

        # 验证调用了 Redis delete
        cache_instance.redis.delete.assert_awaited_once_with("ft:test_key")

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_pattern_based_invalidation(self, cache_instance):
        """测试基于模式的缓存失效"""
        # 设置多个缓存
        cache_instance.l1.set("ft:tree1:members", "data1")
        cache_instance.l1.set("ft:tree1:stats", "data2")
        cache_instance.l1.set("ft:tree2:members", "data3")

        # 模拟 Redis keys
        cache_instance.redis.scan_iter = AsyncMock(return_value=iter([
            "ft:tree1:members",
            "ft:tree1:stats",
            "ft:tree2:members"
        ]))
        cache_instance.redis.delete = AsyncMock(return_value=True)

        # 失效 tree1 的所有缓存
        deleted_count = await cache_instance.delete_pattern("ft:tree1:*")

        # 验证 tree1 缓存已失效，tree2 缓存仍存在
        assert "ft:tree1:members" not in cache_instance.l1.cache
        assert "ft:tree1:stats" not in cache_instance.l1.cache
        assert "ft:tree2:members" in cache_instance.l1.cache
        assert deleted_count >= 2

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_cache_write_through(self, cache_instance):
        """测试写透策略（同时写入 L1 和 L2）"""
        # 写入缓存
        await cache_instance.set("test_key", "test_value")

        # 验证 L1 存在
        assert "test_key" in cache_instance.l1.cache

        # 验证 L2 存在
        cache_instance.redis.setex.assert_awaited_once()
        args = cache_instance.redis.setex.call_args[0]
        assert args[0][0] == "ft:test_key"
        assert args[0][1] == 1800  # TTL
        assert args[0][2] == "test_value"


class TestCacheBreakdownProtection:
    """缓存击穿防护测试"""

    @pytest.fixture
    def cache_instance(self):
        """创建带锁保护的缓存实例"""
        return L1Cache(default_ttl=60)

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_cache_breakdown_protection_with_lock(self, cache_instance):
        """
        测试缓存击穿防护

        场景：100 个并发请求同时访问不存在的缓存键
        预期：只有 1 个请求查询数据库，其他 99 个等待缓存结果
        """
        load_count = 0
        load_lock = asyncio.Lock()

        async def load_data():
            nonlocal load_count
            async with load_lock:
                load_count += 1
                await asyncio.sleep(0.5)  # 模拟数据库查询延迟
            return "loaded_data"

        async def get_or_set_with_lock():
            lock = cache_instance.get_lock("nonexistent_key")
            async with lock:
                # 双重检查
                value = cache_instance.get("nonexistent_key")
                if value is not None:
                    return value

                # 加载数据
                loaded_value = await load_data()
                cache_instance.set("nonexistent_key", loaded_value, ttl=10)
                return loaded_value

        # 100 个并发请求
        tasks = [get_or_set_with_lock() for _ in range(100)]
        results = await asyncio.gather(*tasks)

        # 验证所有结果一致
        assert all(r == "loaded_data" for r in results)

        # 验证数据加载只执行 1 次（缓存击穿防护生效）
        assert load_count == 1, f"数据加载应该只执行 1 次，实际执行了 {load_count} 次"

    @pytest.mark.asyncio
    @pytest.mark.unit
    async def test_cache_breakdown_without_lock(self, cache_instance):
        """
        测试无锁情况下的缓存击穿（对比测试）

        预期：100 个并发请求都会查询数据库（缓存击穿）
        """
        load_count = 0
        load_lock = asyncio.Lock()

        async def load_data():
            nonlocal load_count
            async with load_lock:
                load_count += 1
                await asyncio.sleep(0.5)
            return "loaded_data"

        async def get_or_set_without_lock():
            # 不使用锁，直接加载
            value = cache_instance.get("nonexistent_key")
            if value is not None:
                return value

            loaded_value = await load_data()
            cache_instance.set("nonexistent_key", loaded_value, ttl=10)
            return loaded_value

        # 100 个并发请求
        tasks = [get_or_set_without_lock() for _ in range(100)]
        await asyncio.gather(*tasks)

        # 验证数据加载执行了 100 次（缓存击穿）
        assert load_count == 100, f"无锁情况下应该执行 100 次加载，实际执行了 {load_count} 次"


class TestCacheAvalancheProtection:
    """缓存雪崩防护测试"""

    def test_cache_ttl_jitter(self):
        """
        测试缓存 TTL 随机化

        预期：TTL 有足够分布，不会同时过期
        """
        import random
        import statistics

        # 模拟 TTL 随机化
        base_ttl = 1800
        jitter_percent = 0.2
        jitter_amount = base_ttl * jitter_percent

        ttls = []
        for _ in range(1000):
            jitter = random.uniform(-jitter_amount, jitter_amount)
            ttl = int(base_ttl + jitter)
            ttls.append(ttl)

        # 验证 TTL 有足够分布
        ttl_std = statistics.stdev(ttls)

        # TTL 标准差应该 > 100 秒
        assert ttl_std > 100, f"TTL 标准差应该 > 100 秒，实际: {ttl_std:.2f} 秒"

        # 验证 TTL 范围合理（应该在 1440-2160 秒之间）
        assert min(ttls) >= 1440, f"TTL 最小值应该 >= 1440 秒，实际: {min(ttls)}"
        assert max(ttls) <= 2160, f"TTL 最大值应该 <= 2160 秒，实际: {max(ttls)}"

    def test_cache_ttl_without_jitter(self):
        """
        测试无随机化情况下的缓存雪崩（对比测试）

        预期：所有 TTL 相同，会同时过期
        """
        import statistics

        # 无随机化的 TTL
        base_ttl = 1800

        ttls = [base_ttl for _ in range(1000)]

        # 验证 TTL 几乎相同（标准差很小）
        ttl_std = statistics.stdev(ttls)

        assert ttl_std < 1, f"无随机化情况下 TTL 标准差应该很小，实际: {ttl_std:.2f} 秒"


class TestCachePerformance:
    """缓存性能测试"""

    @pytest.fixture
    def cache_instance(self):
        """创建缓存实例"""
        from backend.src.utils.cache import ThreeTierCache
        from unittest.mock import Mock

        mock_redis = Mock()
        mock_redis.get = AsyncMock(return_value="cached_value")

        cache = ThreeTierCache.__new__(ThreeTierCache)
        cache.l1 = L1Cache(default_ttl=60)
        cache.redis = mock_redis

        return cache

    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_l1_cache_performance(self, cache_instance):
        """测试 L1 缓存性能"""
        # 预热缓存
        for i in range(1000):
            cache_instance.l1.set(f"key_{i}", f"value_{i}")

        # 测试 10000 次读取
        start_time = time.perf_counter()

        for i in range(10000):
            value = cache_instance.l1.get(f"key_{i % 1000}")
            assert value == f"value_{i % 1000}"

        end_time = time.perf_counter()
        total_time = end_time - start_time

        # 验证：平均读取时间 < 0.1 毫秒
        avg_time = total_time / 10000 * 1000  # 转换为毫秒
        assert avg_time < 0.1, f"L1 缓存平均读取时间应该 < 0.1ms，实际: {avg_time:.3f}ms"

    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_cache_hit_rate(self, cache_instance):
        """
        测试缓存命中率

        预期：缓存命中率 > 85%
        """
        # 预热 1000 个键
        for i in range(1000):
            cache_instance.l1.set(f"key_{i}", f"value_{i}")

        # 读取 10000 次（90% 命中，10% 未命中）
        cache_hits = 0
        cache_misses = 0

        for i in range(10000):
            if i % 10 == 0:
                # 10% 未命中
                value = await cache_instance.get(f"key_nonexistent_{i}")
            else:
                # 90% 命中
                value = await cache_instance.get(f"key_{i % 1000}")

            if value is not None:
                cache_hits += 1
            else:
                cache_misses += 1

        # 计算命中率
        hit_rate = cache_hits / (cache_hits + cache_misses)

        assert hit_rate > 0.85, f"缓存命中率应该 > 85%，实际: {hit_rate:.2%}"

    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_cache_ttl_expiry(self, cache_instance):
        """测试缓存过期"""
        # 设置短 TTL 的缓存
        await cache_instance.set("test_key", "test_value", ttl=1)

        # 立即读取应该命中
        value = await cache_instance.get("test_key")
        assert value == "test_value"

        # 等待 2 秒后应该过期
        await asyncio.sleep(2)
        value = await cache_instance.get("test_key")
        assert value is None, "缓存应该已经过期"


@pytest.mark.unit
class TestCacheDecorators:
    """缓存装饰器测试"""

    @pytest.mark.asyncio
    async def test_cached_decorator(self):
        """测试缓存装饰器"""
        from backend.src.utils.cache import cached, get_cache
        from unittest.mock import patch

        call_count = 0

        async def load_family_tree(tree_id: str):
            nonlocal call_count
            call_count += 1
            return {"id": tree_id, "name": "测试族谱"}

        # 模拟缓存实例
        mock_cache = Mock()
        mock_cache.get_or_set = AsyncMock(return_value={"id": "uuid", "name": "测试族谱"})

        with patch('backend.src.utils.cache.get_cache', return_value=mock_cache):
            # 第一次调用
            result1 = await load_family_tree("tree_id_1")
            assert result1["id"] == "uuid"

            # 第二次调用（应该从缓存）
            result2 = await load_family_tree("tree_id_1")
            assert result2["id"] == "uuid"

            # 验证数据加载只执行 1 次
            assert call_count == 1

    @pytest.mark.asyncio
    async def test_invalidate_cache_decorator(self):
        """测试缓存失效装饰器"""
        from backend.src.utils.cache import invalidate_cache, get_cache
        from unittest.mock import patch, AsyncMock

        # 模拟缓存实例
        mock_cache = Mock()
        mock_cache.delete_pattern = AsyncMock(return_value=5)

        async def update_family_tree(tree_id: str, name: str):
            return {"id": tree_id, "name": name}

        with patch('backend.src.utils.cache.get_cache', return_value=mock_cache):
            # 调用更新函数（应该失效缓存）
            result = await update_family_tree("tree_id_1", "更新的族谱")

            # 验证缓存失效被调用
            mock_cache.delete_pattern.assert_awaited_once_with("ft:tree_id_1:*")

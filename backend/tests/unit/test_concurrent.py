"""
并发测试套件
目标：验证乐观锁机制、数据一致性、并发冲突处理
"""

import pytest
import asyncio
import uuid
from datetime import date, datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import pytest_asyncio


class TestOptimisticLocking:
    """乐观锁并发测试"""

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.unit
    async def test_concurrent_update_conflict_detection(self, db_session: AsyncSession):
        """
        测试并发更新冲突检测

        场景：2 个用户同时更新同一个成员
        预期：第二个更新失败，返回 HTTP 409
        """
        from backend.src.models.family_member import FamilyMember
        from backend.src.utils.exceptions import ConflictError

        # 创建测试成员
        test_uuid = uuid.uuid4()
        member = FamilyMember(
            id=test_uuid,
            family_tree_id=uuid.uuid4(),
            created_by=uuid.uuid4(),
            name="张三",
            gender="male",
            generation=5,
            version=1
        )

        db_session.add(member)
        await db_session.commit()
        await db_session.refresh(member)

        # 模拟 2 个并发更新
        async def update_member_v1():
            # 第一个更新（使用 version=1）
            query = select(FamilyMember).where(FamilyMember.id == member.id)
            result = await db_session.execute(query)
            m = result.scalar_one()

            m.name = "张三_v1"
            m.version += 1
            await db_session.commit()
            await db_session.refresh(m)
            return m

        async def update_member_v2():
            # 等待第一个更新
            await asyncio.sleep(0.1)

            # 第二个更新（仍然使用 version=1，应该冲突）
            query = select(FamilyMember).where(FamilyMember.id == member.id)
            result = await db_session.execute(query)
            m = result.scalar_one()

            m.name = "张三_v2"
            m.version += 1
            await db_session.commit()
            await db_session.refresh(m)
            return m

        # 并发执行 2 个更新
        results = await asyncio.gather(
            update_member_v1(),
            update_member_v2(),
            return_exceptions=True
        )

        # 验证：第一个成功，第二个失败（版本冲突）
        assert isinstance(results[0], FamilyMember), "第一个更新应该成功"
        assert results[0].version == 2, "第一个更新的版本应该是 2"

        # 第二个应该失败（版本冲突）
        assert isinstance(results[1], Exception), "第二个更新应该因版本冲突失败"

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.unit
    async def test_concurrent_member_creation(self, db_session: AsyncSession):
        """
        测试并发创建成员

        场景：10 个用户同时创建族谱成员
        预期：所有创建成功，数据一致性保持
        """
        from backend.src.models.family_member import FamilyMember

        family_tree_id = uuid.uuid4()
        created_by = uuid.uuid4()

        async def create_member(index: int):
            member = FamilyMember(
                family_tree_id=family_tree_id,
                created_by=created_by,
                name=f"成员_{index}",
                gender="male",
                generation=5,
                version=0
            )
            db_session.add(member)
            await db_session.commit()
            await db_session.refresh(member)
            return member

        # 10 个并发创建
        tasks = [create_member(i) for i in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 验证：所有创建成功
        assert len(results) == 10
        assert all(isinstance(r, FamilyMember) for r in results)

        # 验证：所有成员 ID 不同（UUID 唯一性）
        ids = [r.id for r in results]
        assert len(set(ids)) == 10, "所有成员 ID 应该不同"

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.integration
    async def test_concurrent_relationship_creation(self, db_session: AsyncSession):
        """
        测试并发创建关系

        场景：5 个用户同时为同一个成员添加子女
        预期：所有关系创建成功，数据一致性保持
        """
        from backend.src.models import Base
        from backend.src.models.family_member import FamilyMember
        from backend.src.models.relationship import FamilyTreeMemberRelationship

        parent_id = uuid.uuid4()
        family_tree_id = uuid.uuid4()
        created_by = uuid.uuid4()

        async def create_child_relationship(index: int):
            # 创建子女成员
            child = FamilyMember(
                family_tree_id=family_tree_id,
                created_by=created_by,
                name=f"子女_{index}",
                gender="male",
                generation=6
            )
            db_session.add(child)
            await db_session.commit()
            await db_session.refresh(child)

            # 创建父母-子女关系
            relationship = FamilyTreeMemberRelationship(
                id=uuid.uuid4(),
                family_tree_id=family_tree_id,
                created_by=created_by,
                parent_id=parent_id,
                child_id=child.id,
                relationship_type="parent-child"
            )
            db_session.add(relationship)
            await db_session.commit()
            await db_session.refresh(relationship)
            return relationship

        # 5 个并发创建
        tasks = [create_child_relationship(i) for i in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 验证：所有创建成功
        assert len(results) == 5
        assert all(isinstance(r, FamilyTreeMemberRelationship) for r in results)

        # 验证：查询数据库，5 个关系都存在
        query = select(FamilyTreeMemberRelationship).where(
            FamilyTreeMemberRelationship.parent_id == parent_id,
            FamilyTreeMemberRelationship.deleted_at == None
        )
        result = await db_session.execute(query)
        relationships = result.scalars().all()

        assert len(relationships) == 5, f"应该有 5 个关系，实际: {len(relationships)}"

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.unit
    async def test_concurrent_delete_with_soft_delete(self, db_session: AsyncSession):
        """
        测试并发软删除

        场景：2 个用户同时软删除同一个成员
        预期：第二个删除会看到已删除的记录
        """
        from backend.src.models.family_member import FamilyMember

        # 创建测试成员
        member = FamilyMember(
            family_tree_id=uuid.uuid4(),
            created_by=uuid.uuid4(),
            name="张三",
            gender="male",
            generation=5,
            deleted_at=None
        )

        db_session.add(member)
        await db_session.commit()
        await db_session.refresh(member)

        # 模拟 2 个并发软删除
        async def soft_delete_member_v1():
            query = select(FamilyMember).where(FamilyMember.id == member.id)
            result = await db_session.execute(query)
            m = result.scalar_one()

            m.deleted_at = datetime.utcnow()
            await db_session.commit()
            await db_session.refresh(m)
            return m

        async def soft_delete_member_v2():
            # 等待第一个删除
            await asyncio.sleep(0.1)

            query = select(FamilyMember).where(FamilyMember.id == member.id)
            result = await db_session.execute(query)
            m = result.scalar_one()

            m.deleted_at = datetime.utcnow()
            await db_session.commit()
            await db_session.refresh(m)
            return m

        # 并发执行 2 个删除
        results = await asyncio.gather(
            soft_delete_member_v1(),
            soft_delete_member_v2(),
            return_exceptions=True
        )

        # 验证：两个都成功（软删除是幂等的）
        assert isinstance(results[0], FamilyMember)
        assert isinstance(results[1], FamilyMember)
        assert results[0].deleted_at is not None
        assert results[1].deleted_at is not None


class TestDataIntegrity:
    """数据完整性测试"""

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.integration
    async def test_foreign_key_constraint_on_concurrent_create(self, db_session: AsyncSession):
        """
        测试并发创建时的外键约束

        场景：并发创建关系时，如果父节点不存在应该失败
        """
        from backend.src.models.family_member import FamilyMember
        from backend.src.models.relationship import FamilyTreeMemberRelationship

        family_tree_id = uuid.uuid4()
        created_by = uuid.uuid4()
        non_existent_parent_id = uuid.uuid4()  # 不存在的父节点

        async def create_child_relationship(index: int):
            # 创建子女成员
            child = FamilyMember(
                family_tree_id=family_tree_id,
                created_by=created_by,
                name=f"子女_{index}",
                gender="male",
                generation=6
            )
            db_session.add(child)
            await db_session.commit()
            await db_session.refresh(child)

            # 创建关系（父节点不存在，应该失败）
            relationship = FamilyTreeMemberRelationship(
                id=uuid.uuid4(),
                family_tree_id=family_tree_id,
                created_by=created_by,
                parent_id=non_existent_parent_id,
                child_id=child.id,
                relationship_type="parent-child"
            )

            try:
                db_session.add(relationship)
                await db_session.commit()
                await db_session.refresh(relationship)
                return relationship
            except Exception as e:
                await db_session.rollback()
                return e

        # 5 个并发创建
        tasks = [create_child_relationship(i) for i in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 验证：所有都应该失败（外键约束）
        assert all(isinstance(r, Exception) for r in results), "所有关系创建都应该失败（外键约束）"

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.integration
    async def test_unique_constraint_on_concurrent_create(self, db_session: AsyncSession):
        """
        测试并发创建时的唯一性约束

        场景：并发创建具有相同唯一约束的记录
        预期：只有一个成功，其他失败
        """
        from backend.src.models.user import User

        # 使用相同的邮箱
        same_email = "duplicate@example.com"

        async def create_user(index: int):
            user = User(
                id=uuid.uuid4(),
                email=same_email,  # 相同邮箱
                password_hash="hash",
                name=f"用户_{index}"
            )

            try:
                db_session.add(user)
                await db_session.commit()
                await db_session.refresh(user)
                return user
            except Exception as e:
                await db_session.rollback()
                return e

        # 5 个并发创建
        tasks = [create_user(i) for i in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 统计成功和失败的数量
        success_count = sum(1 for r in results if not isinstance(r, Exception))
        failure_count = sum(1 for r in results if isinstance(r, Exception))

        # 验证：只有一个成功，其他都失败（唯一性约束）
        assert success_count == 1, f"应该只有一个创建成功，实际: {success_count}"
        assert failure_count == 4, f"应该有四个创建失败，实际: {failure_count}"


class TestConcurrentPerformance:
    """并发性能测试"""

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.performance
    async def test_concurrent_read_performance(self, db_session: AsyncSession):
        """
        测试并发读取性能

        场景：100 个并发读取请求
        预期：响应时间稳定，无超时
        """
        from backend.src.models.family_member import FamilyMember

        # 创建测试成员
        test_member = FamilyMember(
            family_tree_id=uuid.uuid4(),
            created_by=uuid.uuid4(),
            name="测试成员",
            gender="male",
            generation=5
        )

        db_session.add(test_member)
        await db_session.commit()
        await db_session.refresh(test_member)

        # 100 个并发读取
        async def read_member():
            query = select(FamilyMember).where(FamilyMember.id == test_member.id)
            result = await db_session.execute(query)
            return result.scalar_one()

        start_time = time.perf_counter()
        tasks = [read_member() for _ in range(100)]
        results = await asyncio.gather(*tasks)
        end_time = time.perf_counter()

        # 计算性能指标
        total_time = end_time - start_time
        avg_time = (total_time / 100) * 1000  # 转换为毫秒
        throughput = 100 / total_time  # 每秒请求数

        # 验证所有读取成功
        assert len(results) == 100
        assert all(r is not None for r in results)

        # 验证性能指标
        assert avg_time < 100, f"平均响应时间应该 < 100ms，实际: {avg_time:.2f}ms"
        assert throughput > 50, f"吞吐量应该 > 50 RPS，实际: {throughput:.2f} RPS"

    @pytest.mark.asyncio
    @pytest.mark.concurrent
    @pytest.mark.performance
    async def test_concurrent_write_performance(self, db_session: AsyncSession):
        """
        测试并发写入性能

        场景：50 个并发写入请求
        预期：响应时间稳定，数据一致性保持
        """
        from backend.src.models.family_member import FamilyMember

        family_tree_id = uuid.uuid4()
        created_by = uuid.uuid4()

        async def create_member(index: int):
            member = FamilyMember(
                family_tree_id=family_tree_id,
                created_by=created_by,
                name=f"成员_{index}",
                gender="male",
                generation=5,
                version=0
            )

            db_session.add(member)
            await db_session.commit()
            await db_session.refresh(member)
            return member

        start_time = time.perf_counter()
        tasks = [create_member(i) for i in range(50)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.perf_counter()

        # 统计成功和失败
        success_count = sum(1 for r in results if not isinstance(r, Exception))
        failure_count = sum(1 for r in results if isinstance(r, Exception))

        # 计算性能指标
        total_time = end_time - start_time
        avg_time = (total_time / 50) * 1000  # 转换为毫秒
        throughput = 50 / total_time

        # 验证：所有创建成功
        assert success_count == 50, f"应该所有创建成功，成功: {success_count}, 失败: {failure_count}"
        assert all(isinstance(r, FamilyMember) for r in results if not isinstance(r, Exception))

        # 验证性能指标
        assert avg_time < 200, f"平均响应时间应该 < 200ms，实际: {avg_time:.2f}ms"
        assert throughput > 25, f"吞吐量应该 > 25 RPS，实际: {throughput:.2f} RPS"

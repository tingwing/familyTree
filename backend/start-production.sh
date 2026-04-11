#!/bin/bash

# 生产环境启动脚本 - 本地生产环境部署

echo "========================================"
echo "   本地生产环境 - 一键启动"
echo "========================================"
echo ""

# 检查 Python
echo "📋 步骤 1/8: 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到 Python 3"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✅ Python: $PYTHON_VERSION"

# 检查 PostgreSQL
echo ""
echo "📋 步骤 2/8: 检查 PostgreSQL..."
if ! command -v psql &> /dev/null; then
    echo "❌ 错误：未找到 PostgreSQL"
    echo "请先安装：sudo apt install postgresql postgresql-contrib"
    exit 1
fi
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo "❌ 错误：PostgreSQL 未运行"
    echo "请先启动：sudo systemctl start postgresql"
    exit 1
fi
echo "✅ PostgreSQL 运行正常"

# 检查 Redis
echo ""
echo "📋 步骤 3/8: 检查 Redis..."
if ! command -v redis-cli &> /dev/null; then
    echo "❌ 错误：未找到 Redis"
    echo "请先安装：sudo apt install redis-server"
    exit 1
fi
if ! redis-cli ping > /dev/null 2>&1; then
    echo "❌ 错误：Redis 未运行"
    echo "请先启动：sudo systemctl start redis"
    exit 1
fi
echo "✅ Redis 运行正常"

# 检查虚拟环境
echo ""
echo "📋 步骤 4/8: 检查虚拟环境..."
if [ ! -d ".venv" ]; then
    echo "❌ 错误：虚拟环境不存在"
    echo "请先运行：./start.sh"
    exit 1
fi
source .venv/bin/activate
echo "✅ 虚拟环境已激活"

# 检查生产配置文件
echo ""
echo "📋 步骤 5/8: 检查生产配置文件..."
if [ ! -f ".env.production" ]; then
    echo "❌ 错误：.env.production 文件不存在"
    exit 1
fi
echo "✅ 生产配置文件已找到"

# 检查数据库连接
echo ""
echo "📋 步骤 6/8: 检查数据库连接..."
export $(cat .env.production | xargs)
python << 'PYEOF'
import os
try:
    # 从 DATABASE_URL 提取连接信息
    db_url = os.environ.get('DATABASE_URL', '')
    if 'sqlite' in db_url:
        print("❌ 错误：生产环境不能使用 SQLite")
        exit(1)

    # 测试 PostgreSQL 连接
    import asyncpg
    import asyncio

    async def test_connection():
        conn = await asyncpg.connect(db_url)
        version = await conn.fetchval('SELECT version()')
        await conn.close()
        print("✅ 数据库连接成功")
        print(f"   PostgreSQL 版本: {version.split()[1]}")

    asyncio.run(test_connection())
except Exception as e:
    print(f"❌ 数据库连接失败: {e}")
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo "❌ 数据库连接失败"
    exit 1
fi

# 运行数据库迁移
echo ""
echo "📋 步骤 7/8: 运行数据库迁移..."
alembic upgrade head
if [ $? -ne 0 ]; then
    echo "❌ 数据库迁移失败"
    exit 1
fi
echo "✅ 数据库迁移完成"

# 启动应用
echo ""
echo "========================================"
echo "   🚀 正在启动生产环境应用..."
echo "========================================"
echo ""
echo "应用配置："
echo "   🌐 地址: http://localhost:8000"
echo "   📖 文档: http://localhost:8000/docs"
echo "   🗄️  数据库: PostgreSQL"
echo "   🚀 缓存: Redis"
echo "   👷 工作进程: 4"
echo ""
echo "停止应用：按 Ctrl+C"
echo "========================================"
echo ""

# 启动 Uvicorn（生产配置）
uvicorn src.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4 \
    --log-level info \
    --access-log \
    --no-reload

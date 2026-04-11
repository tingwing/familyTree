#!/bin/bash

# 一键启动脚本 - 初学者版

echo "========================================"
echo "   本地部署 - 一键启动"
echo "========================================"
echo ""

# 检查 Python
echo "📋 步骤 1/5: 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到 Python 3"
    echo "请先安装 Python 3.12 或更高版本"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✅ Python: $PYTHON_VERSION"

# 检查目录
echo ""
echo "📋 步骤 2/5: 检查目录..."
if [ ! -f "requirements.txt" ]; then
    echo "❌ 错误：未找到 requirements.txt"
    echo "请确保在项目根目录运行此脚本"
    exit 1
fi
echo "✅ 目录正确"

# 检查虚拟环境
echo ""
echo "📋 步骤 3/5: 检查虚拟环境..."
if [ ! -d ".venv" ]; then
    echo "⚠️  警告：虚拟环境不存在，正在创建..."
    python3 -m venv .venv
    if [ $? -ne 0 ]; then
        echo "❌ 错误：创建虚拟环境失败"
        exit 1
    fi
    echo "✅ 虚拟环境创建成功"
else
    echo "✅ 虚拟环境已存在"
fi

# 激活虚拟环境
echo ""
echo "📋 步骤 4/5: 激活虚拟环境..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "❌ 错误：虚拟环境不完整，正在重新创建..."
    rm -rf .venv
    python3 -m venv .venv
fi
source .venv/bin/activate
if [ $? -ne 0 ]; then
    echo "❌ 错误：激活虚拟环境失败"
    exit 1
fi
echo "✅ 虚拟环境已激活"

# 检查依赖
echo ""
echo "📋 步骤 5/5: 检查依赖..."
if ! python -m pip list 2>/dev/null | grep -q "fastapi"; then
    echo "⚠️  警告：依赖未安装，正在安装..."
    echo "这可能需要几分钟..."
    python -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ 错误：安装依赖失败"
        exit 1
    fi
    echo "✅ 依赖安装完成"
else
    echo "✅ 依赖已安装"
fi

# 检查 .env 文件
echo ""
echo "📋 步骤 6/6: 检查配置文件..."
if [ ! -f ".env" ]; then
    echo "⚠️  警告：.env 文件不存在，正在创建..."
    cat > .env << 'EOF'
DATABASE_URL=sqlite:///./familytree.db
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
JWT_SECRET_KEY=development-secret-key-for-local-use-only
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
EOF
    echo "✅ 配置文件创建完成"
else
    echo "✅ 配置文件已存在"
fi

# 测试数据库连接
echo ""
echo "📋 步骤 7/7: 测试数据库连接..."
python << 'PYEOF'
import sqlite3
try:
    conn = sqlite3.connect('familytree.db')
    print("✅ 数据库连接正常")
    conn.close()
except Exception as e:
    print(f"❌ 数据库连接失败: {e}")
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo "❌ 数据库测试失败"
    exit 1
fi

# 启动应用
echo ""
echo "========================================"
echo "   🚀 正在启动应用..."
echo "========================================"
echo ""
echo "应用将在以下地址运行："
echo "   🌐 http://localhost:8000"
echo "   📖 http://localhost:8000/docs"
echo ""
echo "停止应用：按 Ctrl+C"
echo "========================================"
echo ""

# 启动 Uvicorn
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

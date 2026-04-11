#!/bin/bash

# 依赖安装脚本 - 多家族族谱 SaaS 平台
# 用途：创建虚拟环境并安装所有Python依赖

set -e  # 遇到错误时退出

echo "========================================="
echo "  依赖安装脚本"
echo "========================================="
echo ""

# 检查Python版本
echo "🐍 检查Python版本..."
PYTHON_VERSION=$(python3 --version)
echo "✅ Python版本: $PYTHON_VERSION"
echo ""

# 检查并安装python3-venv
echo "📦 检查python3-venv..."
if command -v python3.12-venv &>/dev/null; then
    echo "✅ python3.12-venv 已安装"
else
    echo "⚠️  python3-venv 未安装"
    echo "📦 正在安装python3-venv..."
    sudo apt update
    sudo apt install -y python3.12-venv
    echo "✅ python3.12-venv 安装完成"
fi
echo ""

# 进入后端目录
cd "$(dirname "$0")/backend" || exit 1

echo "📁 当前目录: $(pwd)"
echo ""

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "🏗️  创建虚拟环境..."
    python3 -m venv venv
    echo "✅ 虚拟环境创建成功"
else
    echo "✅ 虚拟环境已存在"
fi
echo ""

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate
echo "✅ 虚拟环境已激活"
echo "Python路径: $(which python)"
echo ""

# 升级pip到最新版本
echo "⬆️  升级pip..."
python -m pip install --upgrade pip
echo "✅ pip升级完成"
echo ""

# 安装依赖
echo "📦 安装依赖包..."
python -m pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ 依赖安装成功"
    echo ""
else
    echo "❌ 依赖安装失败"
    echo ""
    echo "请检查网络连接和依赖包是否可用"
    exit 1
fi

# 验证关键依赖
echo "🔍 验证关键依赖包..."
REQUIRED_PACKAGES=("sqlalchemy" "fastapi" "structlog" "reportlab" "alembic" "pydantic" "asyncpg" "uvicorn" "python-jose" "passlib" "httpx" "pytest")

MISSING_COUNT=0
for package in "${REQUIRED_PACKAGES[@]}"; do
    if python -c "import $package" 2>/dev/null; echo 'Found'"; then
        echo "  ✅ $package"
    else
        echo "  ❌ $package"
        ((MISSING_COUNT++))
    fi
done

echo ""
if [ $MISSING_COUNT -eq 0 ]; then
    echo "🎉 所有关键依赖包安装成功！"
else
    echo "⚠️  $MISSING_COUNT 个依赖包缺失"
    echo "   请检查requirements.txt并手动安装缺失的包"
fi

echo ""
echo "========================================="
echo "  安装完成"
echo "========================================="
echo ""
echo "下一步："
echo "1. 激活虚拟环境: source backend/venv/bin/activate"
echo "2. 验证导入: python3 -c 'from sqlalchemy import create_engine; print(\"SQLAlchemy可用\")'"
echo "3. 运行测试: pytest tests/unit/ -v"
echo ""

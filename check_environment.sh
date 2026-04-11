#!/bin/bash

# Python环境验证脚本
set -e

echo "========================================="
echo "  Python环境验证"
echo "========================================="
echo ""

# 检查Python版本
echo "🐍 Python版本:"
python3 --version
echo ""

# 检查可用的包管理器
echo "📦 包管理器检查:"
if command -v pip3 &>/dev/null; then
    echo "  pip3: ✅ 可用"
    PIP_CMD="pip3"
elif command -v pip &>/dev/null; then
    echo "  pip: ✅ 可用"
    PIP_CMD="pip"
else
    echo "  pip/pip3: ❌ 不可用"
    PIP_CMD=""
fi

# 检查pip模块
if python3 -c "import pip" 2>/dev/null; then
    echo "  pip模块: ✅ 可用"
else
    echo "  pip模块: ❌ 不可用"
fi

echo ""

# 检查已安装的包
echo "📦 已安装的关键包:"
PACKAGES=("sqlalchemy" "fastapi" "structlog" "reportlab" "alembic" "pydantic" "asyncpg" "uvicorn")

INSTALLED=0
MISSING=0

for package in "${PACKAGES[@]}"; do
    if python3 -c "import $package" 2>/dev/null; print('Found')" 2>&1; then
        echo "  ✅ $package"
        ((INSTALLED++))
    else
        echo "  ❌ $package"
        ((MISSING++))
    fi
done

echo ""
echo "📊 统计:"
echo "  已安装: $INSTALLED/$((${#PACKAGES[@]})"
echo "  缺失: $MISSING/$((${#PACKAGES[@]})"
echo ""

# 检查虚拟环境
echo "🏗️  虚拟环境:"
if [ -d "backend/venv" ]; then
    echo "  backend/venv: ✅ 存在"
elif [ -d "venv" ]; then
    echo "  venv: ✅ 存在"
else
    echo "  venv: ❌ 不存在"
fi

if [ -d ".venv" ]; then
    echo "  .venv: ✅ 存在"
else
    echo "  .venv: ❌ 不存在"
fi

echo ""

# 检查后端服务文件
echo "📁 后端服务文件检查:"
SERVICE_FILES=(
    "backend/src/services/member.py"
    "backend/src/services/export.py"
    "backend/src/services/visualization.py"
    "backend/src/services/permissions.py"
)

for file in "${SERVICE_FILES[@]}"; do
    if [ -f "$file" ]; then
        LINES=$(wc -l < "$file")
        echo "  ✅ $file ($LINES 行)"
    else
        echo "  ❌ $file"
    fi
done

echo ""
echo "========================================="
echo "  验证完成"
echo "========================================="
echo ""

echo "🎯 建议操作:"
echo ""

if [ $MISSING -eq 0 ]; then
    echo "✅ 所有依赖已安装！可以开始测试和开发。"
    echo ""
    echo "验证命令："
    echo "  python3 -c 'from backend.src.services.member import MemberService; print(\"✅ MemberService导入成功\")'"
else
    echo "⚠️  发现 $MISSING 个缺失依赖包"
    echo ""
    echo "安装命令："
    echo "  sudo apt install -y python3-pip"
    echo "  sudo pip3 install -r backend/requirements.txt"
    echo ""
    echo "或者使用用户目录安装（推荐）："
    echo "  python3 -m pip install --user sqlalchemy"
    echo "  python3 -m pip install --user fastapi"
fi

echo ""

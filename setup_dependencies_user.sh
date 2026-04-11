#!/bin/bash

# 用户级别依赖安装脚本 - 无需sudo权限
# 用途：为当前用户安装Python依赖

set -e  # 遇到错误时退出

echo "========================================="
echo "  用户级别依赖安装"
echo "========================================="
echo ""

# 检查Python版本
echo "🐍 检查Python版本..."
PYTHON_VERSION=$(python3 --version)
echo "✅ Python版本: $PYTHON_VERSION"

# 检查Python包含pip
if python3 -c "import pip" 2>/dev/null; then
    PIP_AVAILABLE="yes"
else
    PIP_AVAILABLE="no"
fi
echo "✅ Python pip模块: $PIP_AVAILABLE"

# 检查python3-venv是否可用
if command -v python3.12-venv &>/dev/null; then
    HAS_VENV="yes"
else
    HAS_VENV="no"
fi
echo "✅ python3-12-venv: $HAS_VENV"

# 进入后端目录
cd "$(dirname "$0")/backend" || exit 1
echo "📁 当前目录: $(pwd)"
echo ""

# 方案1：使用get-pip安装到用户目录（无需sudo）
echo "🔧 方案1：使用get-pip安装到用户目录..."

# 下载get-pip.py
GET_PIP_URL="https://bootstrap.pypa.io/get-pip.py"
GET_PIP_PATH="$HOME/.local/bin/get-pip.py"

if [ ! -f "$GET_PIP_PATH" ]; then
    echo "📥 下载get-pip.py..."
    mkdir -p "$HOME/.local/bin"
    curl -sSL "$GET_PIP_URL" -o "$GET_PIP_PATH"
    chmod +x "$GET_PIP_PATH"
    echo "✅ get-pip.py 下载完成"
fi

# 使用get-pip安装pip
if [ ! -f "$HOME/.local/bin/pip" ]; then
    echo "📥 使用get-pip安装pip..."
    python3 "$GET_PIP_PATH" --user install pip
    echo "✅ pip安装完成"
else
    echo "✅ pip已安装"
fi

# 导出路径
export PATH="$HOME/.local/bin:$PATH"
echo "✅ PATH已更新: $PATH"
echo ""

# 创建用户虚拟环境
if [ ! -d "$HOME/.local/venv-familytree" ]; then
    echo "🏗️  创建用户虚拟环境..."
    python3 -m venv "$HOME/.local/venv-familytree"
    echo "✅ 用户虚拟环境创建成功"
else
    echo "✅ 用户虚拟环境已存在"
fi

# 激活用户虚拟环境
echo "🔧 激活用户虚拟环境..."
source "$HOME/.local/venv-familytree/bin/activate"
echo "✅ 用户虚拟环境已激活"
echo ""

# 升级pip到最新版本
echo "⬆️  升级pip..."
pip install --upgrade pip
echo "✅ pip升级完成"
echo ""

# 安装依赖
echo "📦 安装依赖包..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ 依赖安装成功"
    echo ""
else
    echo "❌ 依赖安装失败"
    echo ""
    echo "常见问题："
    echo "  - 网络连接问题"
    echo "  - pip版本过旧"
    echo "  - Python版本不兼容"
    echo ""
    echo "解决方案："
    echo "  - 检查网络连接: ping -c 4 pypi.org"
    echo "  - 手动安装: pip3 install --user <package_name>"
    exit 1
fi

# 验证关键依赖
echo "🔍 验证关键依赖包..."
REQUIRED_PACKAGES=("sqlalchemy" "fastapi" "structlog" "reportlab" "alembic" "pydantic" "asyncpg" "uvicorn" "python-jose" "passlib" "httpx" "pytest")

MISSING_COUNT=0
for package in "${REQUIRED_PACKAGES[@]}"; do
    if python -c "import $package" 2>/dev/null; print('Found')" 2>&1; then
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
    echo "   常见缺失包及安装命令："
    echo ""
    echo "   SQLAlchemy: pip install --user 'sqlalchemy>=2.0,<3.0'"
    echo "   FastAPI: pip install --user 'fastapi>=0.109.0'"
    echo "   structlog: pip install --user 'structlog>=23.0'"
    echo "   ReportLab: pip install --user 'reportlab>=4.0'"
fi

echo ""
echo "========================================="
echo "  安装完成"
echo "========================================="
echo ""
echo "🚀 下一步："
echo ""
echo "1. 激活虚拟环境："
echo "   source $HOME/.local/venv-familytree/bin/activate"
echo ""
echo "2. 验证关键导入："
echo "   python3 -c 'from sqlalchemy import create_engine; print(\"✅ SQLAlchemy可用\")'"
echo "   python3 -c 'from fastapi import FastAPI; print(\"✅ FastAPI可用\")'"
echo "   python3 -c 'import structlog; print(\"✅ structlog可用\")'"
echo ""
echo "3. 验证服务导入："
echo "   python3 -c 'from backend.src.services.member import MemberService; print(\"✅ MemberService可用\")'"
echo "   python3 -c 'from backend.src.services.export import PDFExportService; print(\"✅ ExportService可用\")'"
echo ""
echo "4. 运行测试："
echo "   pytest tests/unit/test_models.py -v"
echo ""

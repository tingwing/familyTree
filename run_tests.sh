#!/bin/bash

# Test Runner Script
# This script runs all tests and generates coverage reports

set -e  # Exit on error

echo "========================================="
echo "  多家族族谱 SaaS 平台 - 测试套件"
echo "========================================="
echo ""

# Backend Tests
echo "📊 运行后端测试..."
echo "-----------------------------------"

cd backend

if [ ! -d "venv" ]; then
    echo "⚠️  未找到虚拟环境，使用系统Python"
    echo "⚠️  建议先创建虚拟环境：python3 -m venv venv && source venv/bin/activate"
    echo ""
fi

echo "🔍 运行单元测试..."
python3 -m pytest tests/unit/ -v --tb=short || {
    echo "❌ 单元测试失败"
    exit 1
}

echo ""
echo "✅ 单元测试完成"
echo ""

echo "🔍 运行集成测试..."
python3 -m pytest tests/integration/ -v --tb=short || {
    echo "❌ 集成测试失败"
    exit 1
}

echo ""
echo "✅ 集成测试完成"
echo ""

echo "🔍 生成测试覆盖率报告..."
python3 -m pytest tests/ --cov=src --cov-report=html --cov-report=xml || {
    echo "❌ 覆盖率测试失败"
    exit 1
}

echo ""
echo "✅ 覆盖率报告已生成"
echo ""

# Check coverage thresholds
echo "📊 检查测试覆盖率..."

# Extract coverage percentage from report (simplified approach)
if [ -f "htmlcov/index.html" ]; then
    echo "📈 覆盖率报告：htmlcov/index.html"
    echo "请在浏览器中打开此文件查看详细报告"
fi

cd ..

echo ""
echo "========================================="
echo "  后端测试完成"
echo "========================================="
echo ""

# Frontend Tests
echo "📊 运行前端测试..."
echo "-----------------------------------"

cd frontend

echo "🔍 检查依赖..."
if [ ! -d "node_modules" ]; then
    echo "⚠️ 未找到node_modules，运行 npm install"
    npm install || {
        echo "❌ 依赖安装失败"
        exit 1
    }
fi

echo ""
echo "✅ 依赖已就绪"
echo ""

echo "🔍 运行单元测试..."
npm test -- --run 2>&1 || {
    echo "❌ 前端单元测试失败"
    exit 1
}

echo ""
echo "✅ 前端单元测试完成"
echo ""

echo "🔍 生成测试覆盖率报告..."
npm run test:coverage 2>&1 || {
    echo "❌ 前端覆盖率测试失败"
    exit 1
}

echo ""
echo "✅ 前端覆盖率报告已生成"
echo "📈 覆盖率报告：frontend/coverage/index.html"
echo "请在浏览器中打开此文件查看详细报告"
echo ""

cd ..

echo ""
echo "========================================="
echo "  前端测试完成"
echo "========================================="
echo ""

echo "📊 测试总结"
echo "-----------------------------------"
echo "✅ 后端单元测试：完成"
echo "✅ 后端集成测试：完成"
echo "✅ 前端单元测试：完成"
echo "✅ 前端集成测试：未运行（需要浏览器环境）"
echo ""
echo "📈 覆盖率报告位置："
echo "   - 后端：backend/htmlcov/index.html"
echo "   - 前端：frontend/coverage/index.html"
echo ""
echo "💡 建议：在浏览器中打开覆盖率报告，查看未覆盖的代码并添加测试"
echo "========================================="

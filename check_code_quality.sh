#!/bin/bash

# Code Quality Check Script
# This script runs all code quality tools and checks

set -e  # Exit on error

echo "========================================="
echo "  多家族族谱 SaaS 平台 - 代码质量检查"
echo "========================================="
echo ""

# Backend Code Quality
echo "📊 运行后端代码质量检查..."
echo "-----------------------------------"

cd backend

echo "🔍 检查 Ruff（代码Linter）..."
if command -v ruff &> /dev/null; then
    echo "✅ Ruff 已安装"

    ruff check src/ --output-format=text 2>&1 || {
        echo "⚠️  Ruff 检查发现问题"
        echo "💡 运行 'ruff check src/ --fix' 自动修复"
    }
else
    echo "⚠️  Ruff 未安装，跳过"
fi

echo ""

echo "🔍 检查 Black（代码格式化）..."
if command -v black &> /dev/null; then
    echo "✅ Black 已安装"

    if black --check src/ 2>&1; then
        echo "✅ Black 格式检查通过"
    else
        echo "⚠️  Black 格式检查未通过"
        echo "💡 运行 'black src/' 自动格式化代码"
    fi
else
    echo "⚠️  Black 未安装，跳过"
fi

echo ""

echo "🔍 检查 MyPy（类型检查）..."
if command -v mypy &> /dev/null; then
    echo "✅ MyPy 已安装"

    mypy src/ 2>&1 || {
        echo "⚠️  MyPy 检查发现问题"
        echo "💡 查看上方错误详情并修复类型问题"
    }
else
    echo "⚠️  MyPy 未安装，跳过"
fi

echo ""

echo "✅ 后端代码质量检查完成"
echo ""

cd ..

# Frontend Code Quality
echo "📊 运行前端代码质量检查..."
echo "-----------------------------------"

cd frontend

echo "🔍 检查 ESLint（代码Linter）..."
if [ -f "node_modules/.bin/eslint" ]; then
    echo "✅ ESLint 已安装"

    npm run lint 2>&1 || {
        echo "⚠️  ESLint 检查发现问题"
        echo "💡 运行 'npm run lint:fix' 自动修复"
    }
else
    echo "⚠️  ESLint 未安装，跳过"
fi

echo ""

echo "🔍 检查 Prettier（代码格式化）..."
if [ -f "node_modules/.bin/prettier" ]; then
    echo "✅ Prettier 已安装"

    if npm run format:check 2>&1; then
        echo "✅ Prettier 格式检查通过"
    else
        echo "⚠️  Prettier 格式检查未通过"
        echo "💡 运行 'npm run format' 自动格式化代码"
    fi
else
    echo "⚠️  Prettier 未安装，跳过"
fi

echo ""

echo "🔍 检查 TypeScript（类型检查）..."
if command -v tsc &> /dev/null; then
    echo "✅ TypeScript 已安装"

    npm run type-check 2>&1 || {
        echo "⚠️  TypeScript 检查发现问题"
        echo "💡 查看上方错误详情并修复类型问题"
    }
else
    echo "⚠️  TypeScript 未安装，跳过"
fi

echo ""

echo "✅ 前端代码质量检查完成"
echo ""

cd ..

echo "========================================="
echo "  代码质量检查完成"
echo "========================================="
echo ""

echo "📊 修复建议"
echo "-----------------------------------"
echo "💡 如果发现任何问题，请按照以下顺序修复："
echo "   1. 运行自动修复命令（如 'ruff check src/ --fix' 或 'npm run lint:fix'）"
echo "   2. 运行修复命令后再次运行检查"
echo "   3. 确保所有检查通过后再继续下一步"
echo ""
echo "💡 代码质量目标："
echo "   - 后端：Ruff/Black/MyPy 全部通过"
echo "   - 前端：ESLint/Prettier/TypeScript 全部通过"
echo "========================================="

#!/bin/bash
# 测试运行脚本

set -e  # 遇到错误时退出

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=====================================${NC}"
echo -e "${BLUE}      多家族族谱 SaaS 测试套件${NC}"
echo -e "${BLUE}====================================${NC}"
echo ""

# 检查Python和pytest是否安装
echo -e "${YELLOW}检查依赖...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: python3 未安装${NC}"
    exit 1
fi

if ! python3 -c "import pytest" 2>/dev/null; then
    echo -e "${YELLOW}正在安装测试依赖...${NC}"
    pip3 install pytest pytest-asyncio pytest-cov pytest-mock 2>&1 | grep -v "already satisfied" || echo "依赖已安装"
fi

echo -e "${GREEN}✓ 依赖检查完成${NC}"
echo ""

# 显示菜单
echo -e "${BLUE}请选择测试类型:${NC}"
echo -e "  1) 运行单元测试"
echo -e "  2) 运行集成测试"
echo -e "  3) 运行所有测试"
echo -e "  4) 查看测试覆盖率"
echo -e "  5) 退出"
echo ""

read -p "请输入选项 (1-5): " choice

case $choice in
    1)
        echo -e "${YELLOW}运行单元测试...${NC}"
        python3 -m pytest tests/unit/ -v \
            --cov=src \
            --cov-report=html \
            --cov-report=term-missing \
            --tb=short
        echo -e "${GREEN}✓ 单元测试完成${NC}"
        echo ""
        echo -e "${BLUE}测试覆盖率报告已生成:${NC}"
        echo "  - HTML: htmlcov/index.html"
        echo "  - 终端: see above output"
        ;;
    2)
        echo -e "${YELLOW}运行集成测试...${NC}"
        python3 -m pytest tests/integration/ -v \
            --tb=short \
            --asyncio-mode=auto
        echo -e "${GREEN}✓ 集成测试完成${NC}"
        ;;
    3)
        echo -e "${YELLOW}运行所有测试...${NC}"
        python3 -m pytest tests/ -v \
            --cov=src \
            --cov-report=html \
            --tb=short \
            --asyncio-mode=auto
        echo -e "${GREEN}✓ 所有测试完成${NC}"
        ;;
    4)
        echo -e "${YELLOW}检查测试覆盖率...${NC}"
        if [ -f "htmlcov/index.html" ]; then
            echo -e "${BLUE}最新覆盖率报告:${NC}"
            python3 -c "
import xml.etree.ElementTree as ET
tree = ET.parse('htmlcov/coverage.xml')
root = tree.getroot()
for cls in root.findall('.//class'):
    name = cls.get('name')
    lines = cls.findall('.//lines')
    coverage = float(lines[0].get('line-rate', '0'))
    print(f'{name}: {coverage:.1%}')
"
"
        else
            echo -e "${YELLOW}未找到覆盖率报告，请先运行测试${NC}"
        ;;
    5)
        echo -e "${YELLOW}退出${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}无效选项${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${BLUE}====================================${NC}"
echo -e "${GREEN}测试执行完成！${NC}"
echo -e "${BLUE}====================================${NC}"

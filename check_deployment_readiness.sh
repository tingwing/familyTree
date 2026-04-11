#!/bin/bash

# 部署环境检查和准备脚本（简化版本）
# 这个脚本用于检查项目部署所需的环境和依赖

echo "========================================="
echo "  多家族族谱 SaaS 平台 - 环境检查"
echo "========================================="
echo ""

SUCCESS_COUNT=0
WARNING_COUNT=0
ERROR_COUNT=0
MAX_SCORE=6

# 成功输出
echo_success() {
    echo -e "\033[1;32m✅ $1"
    ((SUCCESS_COUNT++))
}

# 警告输出
echo_warning() {
    echo -e "\033[1;33m⚠️  $1"
    ((WARNING_COUNT++))
}

# 错误输出
echo_error() {
    echo -e "\033[1;31m❌ $1"
    ((ERROR_COUNT++))
}

# 检查Python
echo ""
echo "========================================="
echo "1️⃣  Python环境"
echo "========================================="

if command -v python3 &>/dev/null; then
    echo_success "python3 命令已安装"
    python3 --version
else
    echo_error "python3 命令不可用（python3 -m pip模式）"
    echo ""
    echo "检查 python3 作为模块可用："
    if python3 -c "print('Python is available')" 2>/dev/null; then
        echo_success "python3 作为模块可用"
    else
        echo_error "python3 作为模块不可用"
    fi
fi

echo ""

# 检查关键Python依赖
echo ""
echo "========================================="
echo "2️⃣  Python依赖"
echo "========================================="

REQUIRED_DEPS=("fastapi" "uvicorn[standard]" "sqlalchemy" "alembic" "asyncpg" "pydantic" "python-jose" "passlib[bcrypt]")

ALL_INSTALLED=true
for dep in "${REQUIRED_DEPS[@]}"; do
    if python3 -c "import $dep" 2>/dev/null; then
        echo_success "$dep - 已安装"
    else
        echo_error "$dep - 未安装"
        ALL_INSTALLED=false
    done

if [ "$ALL_INSTALLED" = false ]; then
    echo_warning "⚠️  部分关键依赖未安装，请运行："
    echo "   pip install -r requirements.txt"
else
    echo_success "✅ 所有关键依赖已安装"
fi

echo ""

# 检查虚拟环境
echo ""
echo "========================================="
echo "3️⃣  虚拟环境"
echo "========================================="

if [ -d "venv" ] || [ -d "env" ]; then
    echo_warning "⚠️  未发现虚拟环境（venv/env）"
    VENV_TYPE="none"
else
    echo_success "✅ 无虚拟环境，将使用系统Python"
    VENV_TYPE="system"
fi

echo ""
echo "虚拟环境类型: $VENV_TYPE"

# 检查环境变量
echo ""
echo "========================================="
echo "4️⃣  环境变量"
echo "========================================="

if [ -f ".env.production" ]; then
    echo_warning "⚠️  发现 .env.production 文件（可能包含敏感信息）"
else
    echo_success "✅ 无 .env.production 文件（安全）"
fi

echo ""

# 检查Docker
echo ""
echo "========================================="
echo "5️⃣ Docker环境"
echo "========================================="

if command -v docker &>/dev/null; then
    echo_success "Docker 已安装"
    docker --version
    docker-compose --version
else
    echo_error "Docker 未安装"
    echo ""
    echo "请先安装Docker："
    echo "   Ubuntu/Debian: sudo apt update && sudo apt install -y docker docker-compose"
    echo "   CentOS/RHEL: sudo yum install -y docker docker-compose"
fi

echo ""

# 检查Docker配置文件
echo ""
echo "========================================="
echo "6️⃣ Docker配置"
echo "========================================="

DOCKER_FILES_FOUND=0
for file in docker-compose.yml docker-compose.prod.yml backend/Dockerfile frontend/Dockerfile; do
    if [ -f "$file" ]; then
        echo_success "$file - 存在"
        ((DOCKER_FILES_FOUND++))
    done

if [ $DOCKER_FILES_FOUND -eq 4 ]; then
    echo_success "✅ 所有Docker配置文件都存在"
else
    echo_warning "⚠️  只找到 $DOCKER_FILES_FOUND/4 个Docker文件"
fi

echo ""

# 检查项目文件
echo ""
echo "========================================="
echo "7️⃣ 项目文件"
echo "========================================="

# 检查核心文件
CORE_FILES=(
    "backend/src/main.py"
    "backend/src/config/settings.py"
    "backend/src/db/session_manager.py"
    "backend/src/services/family_tree.py"
    "backend/src/models/__init__.py"
)

MISSING_CORE_FILES=()
for file in "${CORE_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo_success "$file - 存在"
    else
        echo_error "$file - 缺失"
        MISSING_CORE_FILES+=("$file")
    done

if [ ${#MISSING_CORE_FILES[@]} -gt 0 ]; then
    echo_warning "⚠️  发现 ${#MISSING_CORE_FILES[@]} 个缺失的核心文件"
else
    echo_success "✅ 所有核心文件都存在"
fi

echo ""

# 检查测试文件
echo ""
echo "========================================="
echo "8️⃣ 测试文件"
echo "========================================="

# 统计测试文件
if find backend/tests/unit -name "test_*.py" >/dev/null; then
    TEST_COUNT=$(find backend/tests/unit -name "test_*.py" | wc -l)
    echo_success "后端测试文件数: $TEST_COUNT"
else
    echo_error "后端测试目录不存在"
fi

if find frontend/tests/unit -name "*test*.ts" >/dev/null; then
    TEST_COUNT=$(find frontend/tests/unit -name "*test*.ts" | wc -l)
    echo_success "前端测试文件数: $TEST_COUNT"
else
    echo_error "前端测试目录不存在"
fi

# 检查文档文件
echo ""
echo "========================================="
echo "9️⃣ 文档文件"
echo "========================================="

DOC_FILES=(
    "TESTING.md"
    "CODE_QUALITY.md"
    "IMPLEMENTATION_PROGRESS.md"
    "DEPLOYMENT.md"
    "SERVICE_IMPLEMENTATION.md"
)

DOC_COUNT=0
for file in "${DOC_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo_success "$file - 存在"
        ((DOC_COUNT++))
    else
        echo_error "$file - 缺失"
done

echo_success "文档文件总数: $DOC_COUNT"

# 检查自动化脚本
echo ""
echo "========================================="
echo "10️⃣ 自动化脚本"
echo "========================================="

SCRIPT_FILES=(
    "run_tests.sh"
    "check_code_quality.sh"
)

for file in "${SCRIPT_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo_success "$file - 存在"
        ((SUCCESS_COUNT++))
    else
        echo_error "$file - 缺失"
done

# 计算部署就绪评分
echo ""
echo "========================================="
echo "📊 部署就绪评分"
echo "========================================="

SCORE=0
MAX_SCORE=6

# Python环境 (1分)
if [ "$ALL_INSTALLED" = true ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
fi

# Python依赖 (1分)
if [ "$ALL_INSTALLED" = true ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
fi

# 虚拟环境 (1分)
if [ "$VENV_TYPE" = "system" ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
else
    echo_warning "使用虚拟环境"
fi

# 环境变量 (1分)
if [ -f ".env.production" ]; then
    echo_warning "生产环境变量文件存在（部署前需要删除）"
    ((SCORE+=1))
    ((MAX_SCORE++))
else
    echo_success "无生产环境变量文件（安全）"
    ((SCORE+=1))
    ((MAX_SCORE++))
fi

# Docker环境 (1分)
if command -v docker &>/dev/null; then
    ((SCORE+=1))
    ((MAX_SCORE++))
    ((DOCKER_FILES_FOUND+=1))
else
    echo_error "Docker未安装"
fi

# 项目文件 (1分)
if [ ${#MISSING_CORE_FILES[@]} -eq 0 ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
elif [ ${#MISSING_CORE_FILES[@]} -le 3 ]; then
    echo_warning "1-2个核心文件缺失"
    ((SCORE+=0))
else
    echo_success "所有核心文件存在"
fi

# 测试文件 (1分)
if [ "$TEST_COUNT" -gt 0 ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
else
    echo_error "测试文件不足"
fi

# 文档文件 (1分)
if [ $DOC_COUNT -ge 4 ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
else
    echo_error "文档文件不足"
fi

# 自动化脚本 (1分)
if [ ${SUCCESS_COUNT} -ge 2 ]; then
    ((SCORE+=1))
    ((MAX_SCORE++))
else
    echo_error "自动化脚本不足"
fi

# 计算百分比
PERCENTAGE=$((SCORE * 100 / MAX_SCORE))

echo ""
echo "========================================="
echo "📊 评估结果"
echo "========================================="
echo ""
echo "得分: $SCORE / $MAX_SCORE ($PERCENTAGE%)"
echo ""

if [ $PERCENTAGE -ge 80 ]; then
    echo ""
    echo "✅ 部署就绪 - 可以开始部署"
    echo ""
    echo "========================================="
    echo "下一步建议："
    echo "1. 创建生产环境变量文件："
    echo "   cp .env.production.example .env.production"
    echo "   nano .env.production"
    echo ""
    echo "2. 运行Docker Compose启动服务："
    echo "   cd /home/wing/familyTree"
    echo "   docker-compose -f docker-compose.yml up -d"
    echo ""
    echo "3. 检查服务状态："
    echo "   docker-compose -f docker-compose.yml ps"
    echo "   curl http://localhost:8000/health"
    echo ""
    echo "4. 查看日志："
    echo "   docker-compose -f docker-compose.yml logs backend -f --tail=50"
    echo ""
elif [ $PERCENTAGE -ge 50 ]; then
    echo ""
    echo "⚠️  基本就绪 - 部分配置需要完成"
    echo ""
    echo "下一步建议："
    echo "1. 完成缺失的依赖包安装"
    echo "   pip install -r requirements.txt"
    echo ""
    echo "2. 运行测试验证代码"
    echo "   python3 -m pytest tests/ -v"
    echo "   npm test"
    echo ""
else
    echo ""
    echo "❌ 部署环境未就绪 - 需要完成基础配置"
    echo ""
    echo "下一步建议："
    echo "1. 请先完成以上检查步骤"
    echo "2. 参考本文档：docs/DEPLOYMENT.md"
    echo "   联系技术支持"
fi

echo ""
echo "========================================="
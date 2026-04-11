#!/bin/bash

# 生产部署脚本
# 使用方法: ./deploy.sh [start|stop|restart|logs|status]

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查 Docker 是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}错误: Docker 未安装${NC}"
        exit 1
    fi
}

# 检查环境变量文件
check_env_file() {
    if [ ! -f .env ]; then
        echo -e "${YELLOW}警告: .env 文件不存在${NC}"
        echo -e "${YELLOW}正在从 .env.production 创建 .env...${NC}"
        cp .env.production .env
        echo -e "${RED}请编辑 .env 文件并设置所有必需的值！${NC}"
        echo -e "${YELLOW}重要：必须更改以下值：${NC}"
        echo -e "  - POSTGRES_PASSWORD"
        echo -e "  - JWT_SECRET_KEY"
        echo -e "  - CORS_ORIGINS"
        read -p "按 Enter 继续，或 Ctrl+C 取消..."
    fi
}

# 生成随机密钥
generate_secret_key() {
    echo -e "${GREEN}生成 JWT 密钥...${NC}"
    SECRET=$(openssl rand -hex 32)
    echo -e "${GREEN}生成的密钥: $SECRET${NC}"
    read -p "是否要使用此密钥？(y/n): " confirm
    if [ "$confirm" == "y" ]; then
        sed -i "s/^JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$SECRET/" .env
        echo -e "${GREEN}密钥已更新到 .env${NC}"
    else
        echo -e "${YELLOW}请在 .env 文件中手动设置 JWT_SECRET_KEY${NC}"
    fi
}

# 构建镜像
build_image() {
    echo -e "${GREEN}构建 Docker 镜像...${NC}"
    docker build -t familytree-backend:latest .
}

# 启动服务
start_services() {
    check_docker
    check_env_file

    echo -e "${GREEN}启动生产服务...${NC}"

    # 使用生产配置启动
    docker-compose -f docker-compose.prod.yml up -d

    echo -e "${GREEN}服务已启动${NC}"
    echo -e "${YELLOW}查看日志: ./deploy.sh logs${NC}"
    echo -e "${YELLOW}查看状态: ./deploy.sh status${NC}"
}

# 停止服务
stop_services() {
    check_docker
    echo -e "${YELLOW}停止服务...${NC}"
    docker-compose -f docker-compose.prod.yml down
    echo -e "${GREEN}服务已停止${NC}"
}

# 重启服务
restart_services() {
    echo -e "${YELLOW}重启服务...${NC}"
    stop_services
    start_services
}

# 查看日志
show_logs() {
    check_docker
    docker-compose -f docker-compose.prod.yml logs -f
}

# 查看状态
show_status() {
    check_docker
    echo -e "${GREEN}容器状态:${NC}"
    docker-compose -f docker-compose.prod.yml ps
}

# 查看健康检查
health_check() {
    check_docker
    echo -e "${GREEN}检查服务健康...${NC}"

    if curl -s http://localhost:8002/health > /dev/null; then
        echo -e "${GREEN}✅ 后端健康${NC}"
    else
        echo -e "${RED}❌ 后端不健康${NC}"
    fi

    if docker ps | grep -q familytree-db; then
        echo -e "${GREEN}✅ PostgreSQL 运行中${NC}"
    else
        echo -e "${RED}❌ PostgreSQL 未运行${NC}"
    fi

    if docker ps | grep -q familytree-redis; then
        echo -e "${GREEN}✅ Redis 运行中${NC}"
    else
        echo -e "${RED}❌ Redis 未运行${NC}"
    fi

    if docker ps | grep -q familytree-nginx; then
        echo -e "${GREEN}✅ Nginx 运行中${NC}"
    else
        echo -e "${RED}❌ Nginx 未运行${NC}"
    fi
}

# 备份数据库
backup_database() {
    check_docker
    BACKUP_DIR="./backups"
    mkdir -p $BACKUP_DIR

    BACKUP_FILE="$BACKUP_DIR/familytree_$(date +%Y%m%d_%H%M%S).sql"

    echo -e "${GREEN}备份数据库到: $BACKUP_FILE${NC}"
    docker exec familytree-db pg_dump -U familytree -d familytree > $BACKUP_FILE

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ 备份成功${NC}"
        gzip $BACKUP_FILE
        echo -e "${GREEN}✅ 备份已压缩: $BACKUP_FILE.gz${NC}"
    else
        echo -e "${RED}❌ 备份失败${NC}"
        exit 1
    fi
}

# 清理
cleanup() {
    check_docker
    echo -e "${YELLOW}清理旧的镜像和容器...${NC}"
    docker system prune -f
    echo -e "${GREEN}清理完成${NC}"
}

# 显示帮助
show_help() {
    echo "用法: ./deploy.sh [命令]"
    echo ""
    echo "命令:"
    echo "  start       启动生产服务"
    echo "  stop        停止服务"
    echo "  restart     重启服务"
    echo "  logs        查看实时日志"
    echo "  status      查看容器状态"
    echo "  health      检查服务健康"
    echo "  backup      备份数据库"
    echo "  cleanup     清理旧的镜像和容器"
    echo "  secret      生成新的 JWT 密钥"
    echo "  build       重新构建镜像"
    echo "  help        显示此帮助信息"
}

# 主逻辑
case "${1:-}" in
    start)
        start_services
        ;;
    stop)
        stop_services
        ;;
    restart)
        restart_services
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    health)
        health_check
        ;;
    backup)
        backup_database
        ;;
    cleanup)
        cleanup
        ;;
    secret)
        generate_secret_key
        ;;
    build)
        build_image
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo -e "${RED}未知命令: $1${NC}"
        echo ""
        show_help
        exit 1
        ;;
esac

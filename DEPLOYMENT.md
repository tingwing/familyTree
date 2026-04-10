# 生产环境部署指南

本文档提供生产环境部署的完整指南。

## 前置要求

### 必备条件
- [x] GitHub仓库访问权限
- [x] Docker和Docker Compose已安装
- [x] 服务器环境（推荐配置）
  - CPU: 2核4核
  - 内存: 8GB+
  - 磁盘: 100GB SSD
- [x] 域名已配置并指向服务器
- [x] SSL证书已准备（Let's Encrypt或自签名）
- [x] 数据库强密码已生成
- [x] JWT密钥已生成（至少32字符随机字符串）

### 可选条件
- [ ] 域名DNS解析已配置
- [ ] CDN已配置（阿里云OSS或AWS S3）
- [ ] 监控系统已设置（Sentry、Prometheus）
- [ ] 支付已配置（Stripe）
- [ ] 备份系统已配置

## 部署步骤

### 1. 服务器环境准备

#### 1.1 安装Docker和Docker Compose
```bash
# 更新包索引
sudo apt-get update
sudo apt-get install -y docker docker-compose docker-compose-plugin

# 验证安装
docker --version
docker-compose --version
```

#### 1.2 创建项目目录
```bash
# 克隆项目
git clone https://github.com/tingwing/familyTree.git
cd familyTree
git checkout 001-family-tree-saas

# 创建必要的目录
mkdir -p logs config/nginx ssl backups
```

#### 1.3 配置环境变量
```bash
# 复制环境变量模板
cp .env.production.example .env.production

# 编辑环境变量（必须修改以下值）
nano .env.production
```

**必须修改的环境变量**：
```bash
# 数据库密码 (生成强密码)
POSTGRES_PASSWORD=$(openssl rand -base64 32 | tr -d '/=' | head -c 32)

# JWT密钥
SECRET_KEY=$(openssl rand -base64 32 | tr -d '/=' | head -c 32)

# 数据库URL（使用上面的用户名和密码）
DATABASE_URL="postgresql+asyncpg://familytree:${POSTGRES_PASSWORD}@postgres:5432/familytree"

# Sentry DSN
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
```

### 2. SSL证书配置

#### 2.1 使用Let's Encrypt (推荐）
```bash
# 安装Certbot
sudo apt-get install -y certbot

# 获取SSL证书（需要域名已解析）
sudo certbot certonly --standalone -d nginx --agree-tos --email your-email@example.com your-domain.com

# 证书位置
/etc/letsencrypt/live/your-domain.com/fullchain.pem
/etc/letsencrypt/live/your-domain.com/privkey.pem
```

#### 2.2 自签名SSL证书（仅用于测试）
```bash
# 生成自签名证书（仅用于开发/测试环境）
mkdir -p ssl
openssl req -x509 -sha256 -days 365 -nodes -subj '/CN=your-domain.com' \
  -keyout ssl/privkey.pem \
  -out ssl/fullchain.pem
```

### 3. Nginx配置

#### 3.1 主配置文件
```nginx
# /etc/nginx/nginx.conf
upstream backend {
    server backend:8000;
    keepalive 32;
}

upstream frontend {
    server frontend:4173;
    keepalive 32;
}

server {
    listen 80;
    listen [::]:443 ssl http2;

    # SSL证书配置
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";

    # 后端API
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时和大小限制
        client_max_body_size 10M;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;

        # CORS（如果后端未配置）
        add_header 'Access-Control-Allow-Origin' 'https://api.familytree.com' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, PUT, DELETE, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Authorization, Content-Type' always;
        add_header 'Access-Control-Allow-Credentials' 'true' always;

        # 缓存控制
        proxy_cache_bypass $http_backend;
    }

    # 前端静态文件
    location / {
        alias /frontend;
        try_files $uri /index.html $uri/;
        root /app/frontend/dist;
        index index.html;
        expires 1y;
        add_header Cache-Control "public, max-age=31536000";

        # Gzip压缩
        gzip on;
        gzip_types text/plain text/css application/json application/javascript application/x-javascript text/xml application/xml application/xml+rss text/javascript;
        gzip_min_length 1000;
    }

    # 健康检查
    location /health {
        proxy_pass http://backend:8000/health;
        access_log off;
    }

    location /metrics {
        proxy_pass http://backend:8000/metrics;
        access_log off;
    }
}
```

### 4. 应用容器化

#### 4.1 后端Dockerfile优化
```dockerfile
# backend/Dockerfile (生产环境版本)
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    musl-dev \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 创建非root用户
RUN useradd -m -s /bin/bash appuser

# 设置环境
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PATH=/app/.local/bin:$PATH

# 切换到非root用户
USER appuser

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read() == 'OK'" \
  || exit 1

# 启动应用
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

#### 4.2 前端Dockerfile优化
```dockerfile
# frontend/Dockerfile (生产环境版本)
FROM node:18-alpine AS builder

WORKDIR /app

# 复制package文件
COPY package*.json ./

# 安装依赖
RUN npm ci --only=production

# 构建应用
RUN npm run build

# 生产环境镜像
FROM nginx:alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf

# 暴露端口
EXPOSE 80 443

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]
```

### 5. 启动生产环境

#### 5.1 使用Docker Compose
```bash
# 进入项目目录
cd /path/to/familyTree

# 启动生产环境
docker-compose -f docker-compose.prod.yml up -d

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f

# 查看服务状态
docker-compose -f docker-compose.prod.yml ps
```

#### 5.2 启动顺序
Docker Compose会按照依赖顺序启动服务：
1. postgres (数据库)
2. redis (缓存)
3. backend (API)
4. frontend (前端)
5. nginx (反向代理)

#### 5.3 查看日志
```bash
# 查看所有服务日志
docker-compose -f docker-compose.prod.yml logs

# 查看特定服务日志
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs postgres

# 实时跟踪日志
docker-compose -f docker-compose.prod.yml logs -f
```

### 6. 数据库迁移

#### 6.1 运行迁移
```bash
# 进入后端容器
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head

# 查看迁移历史
docker-compose -f docker-compose.prod.yml exec backend alembic history

# 回滚迁移（如果需要）
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade -1
```

#### 6.2 初始化数据库
```bash
# 创建表结构
docker-compose -f docker-compose.prod.yml exec backend python3 -m alembic upgrade head

# 或者手动创建表
docker-compose -f docker-compose.prod.yml exec backend python3 -m src.models
```

### 7. 监控和日志

#### 7.1 查看日志
```bash
# 实时查看所有日志
docker-compose -f docker-compose.prod.yml logs -f

# 查看后端日志
docker-compose -f docker-compose.prod.yml logs backend

# 查看Nginx日志
docker logs familytree-nginx-prod
```

#### 7.2 查看服务健康状态
```bash
# 检查后端健康
curl http://your-domain.com/health

# 检查前端
curl http://your-domain.com

# 检查所有服务
docker-compose -f docker-compose.prod.yml ps
```

#### 7.3 监控指标
访问以下监控面板查看应用性能：
- Prometheus: http://your-domain.com:9090/metrics
- Sentry: https://your-sentry-dsn@sentry.io
- APM: http://your-apm-server

### 8. 备份策略

#### 8.1 数据库备份
```bash
# 手动备份数据库
docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U familytree -h localhost -U familytree | gzip > backups/familytree_$(date +%Y%m%d).sql.gz

# 恢复备份
gunzip -c backups/familytree_20260410.sql.gz | docker-compose -f docker-compose.prod.yml exec -T postgres psql -U familytree -h localhost
```

#### 8.2 自动备份配置
使用定时任务（cron或systemd）自动执行备份：

```bash
# 编辑crontab
crontab -e

# 添加定时备份任务（每天凌晨2点）
0 2 * * /usr/bin/docker-compose -f /path/to/familyTree/docker-compose.prod.yml exec postgres pg_dump -U familytree -h localhost | gzip > /backups/familytree_$(date +\%Y%m%d).sql.gz

# 添加日志备份任务（每小时）
0 * * * /usr/bin/docker-compose -f /path/to/familyTree/docker-compose.prod.yml logs backend > /backups/backend_$(date +\%Y%m%d\%H%M%S).log
```

### 9. 性能优化

#### 9.1 数据库连接池配置
已在`.env.production`中配置：
- `WORKERS`: 4 (生产环境推荐4-8个Worker）
- `MAX_CONNECTIONS`: 100
- `CONNECTION_POOL_SIZE`: 20

#### 9.2 Redis缓存策略
- 族谱基本信息：1小时过期
- 用户权限：30分钟过期
- 可视化数据：10分钟过期
- 搜索结果：5分钟过期

#### 9.3 静态资源优化
- Nginx启用Gzip压缩
- 设置浏览器缓存头
- 使用CDN分发静态资源

### 10. 安全加固

#### 10.1 网络安全
- 配置防火墙规则（只开放必要端口：80, 443, 5432, 6379）
- 使用fail2ban防止暴力破解
- 启用不必要的Docker端口映射
- 定期更新Docker镜像

#### 10.2 应用安全
- 使用强密码策略（已在环境变量中配置）
- 启用调试模式（`DEBUG=false`）
- 配置CORS白名单（已在环境变量中配置）
- 实施速率限制（已在环境变量中配置）
- 定期更新依赖包

#### 10.3 数据安全
- 使用参数化查询防止SQL注入
- 启用PostgreSQL日志审计
- 定期备份数据库（已在备份策略中配置）
- 加密敏感配置（数据库密码、API密钥）

### 11. 故障排查

#### 11.1 常见问题

**容器无法启动**
```bash
# 查看容器状态
docker-compose -f docker-compose.prod.yml ps

# 查看容器日志
docker-compose -f docker-compose.prod.yml logs [container_name]

# 检查资源使用
docker stats

# 重建容器
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d --force-recreate
```

**数据库连接失败**
```bash
# 检查数据库容器状态
docker-compose -f docker-compose.prod.yml logs postgres

# 检查数据库连接
docker-compose -f docker-compose.prod.yml exec backend python3 -c "from src.db.connection import check_connection; print(check_connection())"

# 重启数据库容器
docker-compose -f docker-compose.prod.yml restart postgres
```

**502/504错误**
```bash
# 检查后端日志
docker-compose -f docker-compose.prod.yml logs backend | grep "502\|504"

# 常见原因：
# - 数据库未准备好
# - Redis连接失败
# - 端口冲突
# - 内存不足
# - 磁盘空间不足
```

**性能问题**
```bash
# 检查响应时间
time curl http://your-domain.com/health

# 检查数据库性能
docker-compose -f docker-compose.prod.yml exec postgres psql -U familytree -c "EXPLAIN ANALYZE"
```

#### 11.2 监控和日志

**查看关键指标**
```bash
# 应用性能
curl http://your-domain.com/metrics

# 错误率
curl http://your-domain.com/metrics | grep error_rate

# 数据库连接池
curl http://your-domain.com/metrics | grep connection_pool
```

**查看错误追踪**
```bash
# 访问Sentry面板
https://your-sentry-dsn@sentry.io

# 查看错误趋势
# 设置错误告警（如：每小时错误数超过10次）
```

### 12. 回滚策略

#### 12.1 快速回滚
```bash
# 回滚到上一个版本
git revert HEAD

# 使用Docker Compose重启服务
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d
```

#### 12.2 数据库迁移回滚
```bash
# 回滚到指定迁移
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade -1

# 回滚到基础版本
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade base
```

### 13. CI/CD自动化

#### 13.1 GitLab CI配置
项目已包含`.gitlab-ci.yml`配置，实现以下自动化：

- **代码提交时**：运行测试
- **合并到develop分支时**：构建Docker镜像
- **合并到main分支时**：部署到生产环境

#### 13.2 部署流程
```
develop分支 → 代码审查 → 运行测试 → 构建镜像 → 推送到registry
            ↓
main分支 → 部署到生产服务器 → 健康检查 → 回滚（如需要）
```

## 检查清单

部署前检查：
- [ ] 所有环境变量已配置
- [ ] SSL证书已准备
- [ ] 数据库密码已生成
- [ ] Nginx配置已完成
- [ ] 防火墙规则已配置
- [ ] 监控系统已设置

部署后检查：
- [ ] 所有容器正常运行
- [ ] 健康检查端点正常
- [ ] 数据库连接正常
- [ ] Redis缓存正常
- [ ] 日志正常输出
- [ ] 性能指标正常

验证检查：
- [ ] 前端可以访问
- [ ] API端点响应正常
- [ ] 用户可以登录注册
- [ ] 数据持久化正常
- [ ] 备份系统正常
- [ ] 监控告警正常

## 联系和支持

如有部署问题，请按以下优先级联系：

**紧急问题**（生产环境不可用）：
- 电话：400-XXX-XXXX
- 邮箱：support@familytree.com
- 工作时间：周一至周五 9:00-18:00

**一般问题**（功能异常、性能问题）：
- 邮箱：dev@familytree.com
- 工作时间：周一至周五 9:00-18:00

**咨询和建议**（架构、性能优化等）：
- 邮箱：architecture@familytree.com
- 工作时间：周一至周五 9:00-18:00

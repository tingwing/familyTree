# 生产环境部署指南

## 目录

1. [前置要求](#前置要求)
2. [部署步骤](#部署步骤)
3. [安全配置](#安全配置)
4. [域名和SSL](#域名和ssl)
5. [监控和日志](#监控和日志)
6. [备份策略](#备份策略)
7. [故障排查](#故障排查)

---

## 前置要求

### 服务器要求

- **操作系统**: Linux (Ubuntu 20.04+ 推荐)
- **内存**: 最低 2GB，推荐 4GB+
- **磁盘**: 最低 20GB，推荐 50GB+
- **CPU**: 最低 2 核，推荐 4 核+

### 软件要求

- Docker 20.10+
- Docker Compose 2.0+
- OpenSSL（用于生成 SSL 密钥）

### 网络要求

- 公网 IP
- 开放端口：80, 443
- 域名（用于 HTTPS）

---

## 部署步骤

### 1. 准备服务器

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 添加用户到 docker 组
sudo usermod -aG docker $USER

# 重新登录以使组更改生效
newgrp docker
```

### 2. 克隆代码

```bash
# 克隆仓库
git clone <your-repo-url> /opt/familytree
cd /opt/familytree/backend
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.production .env

# 编辑 .env 文件
nano .env
```

**必须修改的值**：

```bash
# 数据库密码（必须更改）
POSTGRES_PASSWORD=your_strong_password_here

# JWT 密钥（必须更改）
JWT_SECRET_KEY=your_32_char_random_hex_key

# 允许的域名（必须更改）
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Nginx 配置中的域名（必须更改）
# 编辑 nginx/nginx.conf
server_name yourdomain.com www.yourdomain.com;
```

### 4. 生成安全密钥

```bash
# 使用部署脚本生成 JWT 密钥
./deploy.sh secret
```

或手动生成：

```bash
# 生成随机密钥
openssl rand -hex 32
```

### 5. 获取 SSL 证书

**方案 A：Let's Encrypt（免费）**

```bash
# 安装 Certbot
sudo apt install certbot -y

# 获取证书
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# 证书位置
# /etc/letsencrypt/live/yourdomain.com/fullchain.pem
# /etc/letsencrypt/live/yourdomain.com/privkey.pem

# 复制到项目目录
mkdir -p nginx/ssl
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
sudo chmod 644 nginx/ssl/*
```

**方案 B：自签名证书（测试用）**

```bash
# 生成自签名证书
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem -out nginx/ssl/cert.pem \
  -subj "/C=CN/ST=State/L=City/O=Organization/CN=yourdomain.com"

# 设置权限
chmod 600 nginx/ssl/key.pem
chmod 644 nginx/ssl/cert.pem
```

**方案 C：商业证书（生产推荐）**

从 SSL 提供商（如 DigiCert, Let's Encrypt 商业版）购买证书，然后：

```bash
# 放置证书文件
cp your-certificate.crt nginx/ssl/cert.pem
cp your-private-key.key nginx/ssl/key.pem
```

### 6. 构建并启动服务

```bash
# 构建镜像
./deploy.sh build

# 启动服务
./deploy.sh start

# 检查状态
./deploy.sh status

# 检查健康
./deploy.sh health
```

### 7. 配置 DNS

在域名提供商处配置 DNS 记录：

```
类型: A
主机记录: @
值: <your-server-ip>
TTL: 3600

类型: A
主机记录: www
值: <your-server-ip>
TTL: 3600
```

### 8. 验证部署

```bash
# 健康检查
curl https://yourdomain.com/health

# 访问 API 文档
https://yourdomain.com/docs

# 查看日志
./deploy.sh logs
```

---

## 安全配置

### 1. 防火墙设置

```bash
# UFW 防火墙配置
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# 查看状态
sudo ufw status
```

### 2. fail2ban 防护（推荐）

```bash
# 安装 fail2ban
sudo apt install fail2ban -y

# 配置 SSH 防护
sudo nano /etc/fail2ban/jail.local
```

```ini
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 3
```

```bash
# 重启 fail2ban
sudo systemctl restart fail2ban
```

### 3. 系统加固

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装安全工具
sudo apt install -y fail2ban ufw unattended-upgrades

# 配置自动安全更新
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 4. 密码策略

- 数据库密码：最少 16 字符，包含大小写字母、数字、特殊字符
- JWT 密钥：32 字符十六进制字符串
- 服务器 SSH 密码：最少 12 字符
- 定期轮换密码（每 90 天）

---

## 监控和日志

### 1. 容器监控

```bash
# 查看容器资源使用
docker stats

# 查看容器状态
docker-compose -f docker-compose.prod.yml ps
```

### 2. 应用日志

```bash
# 查看所有服务日志
./deploy.sh logs

# 查看特定服务日志
docker logs -f familytree-backend
docker logs -f familytree-db
docker logs -f familytree-redis

# 查看最近 100 行
docker logs --tail 100 familytree-backend
```

### 3. 系统日志

```bash
# 应用日志
sudo journalctl -u docker -f

# 系统日志
sudo journalctl -xe -f

# 内核日志
dmesg | tail
```

### 4. 资源监控

```bash
# 磁盘使用
df -h

# 内存使用
free -h

# CPU 使用
top

# 网络连接
netstat -tulpn
```

### 5. 设置日志轮换

在 `docker-compose.prod.yml` 中添加：

```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

---

## 备份策略

### 1. 自动备份脚本

创建 `scripts/backup.sh`：

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份数据库
docker exec familytree-db pg_dump -U familytree -d familytree | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# 备份 Redis 数据
docker exec familytree-redis redis-cli BGSAVE
docker cp familytree-redis:/data/dump.rdb $BACKUP_DIR/redis_$DATE.rdb

# 删除 7 天前的备份
find $BACKUP_DIR -type f -mtime +7 -delete

# 记录备份
echo "备份完成: $DATE" >> $BACKUP_DIR/backup.log
```

### 2. 设置 Cron 任务

```bash
# 编辑 crontab
crontab -e

# 每天凌晨 2 点备份
0 2 * * * /opt/familytree/backend/scripts/backup.sh

# 每周日凌晨 3 点清理
0 3 * * 0 /opt/familytree/backend/scripts/cleanup.sh
```

### 3. 使用部署脚本备份

```bash
# 手动备份
./deploy.sh backup
```

### 4. 恢复数据库

```bash
# 恢复数据库
gunzip < backup.sql.gz | docker exec -i familytree-db psql -U familytree -d familytree
```

---

## 故障排查

### 1. 容器无法启动

```bash
# 查看容器日志
docker logs familytree-backend

# 检查配置
docker-compose -f docker-compose.prod.yml config

# 重新构建镜像
./deploy.sh build
```

### 2. 数据库连接失败

```bash
# 检查数据库容器
docker ps | grep familytree-db

# 检查数据库日志
docker logs familytree-db

# 测试数据库连接
docker exec -it familytree-db psql -U familytree -d familytree
```

### 3. Redis 连接失败

```bash
# 检查 Redis 容器
docker ps | grep familytree-redis

# 测试 Redis 连接
docker exec -it familytree-redis redis-cli ping
```

### 4. Nginx 502 错误

```bash
# 检查后端健康
curl http://localhost:8002/health

# 检查 Nginx 日志
docker logs familytree-nginx

# 检查上游配置
docker exec -it familytree-nginx cat /etc/nginx/nginx.conf
```

### 5. SSL 证书问题

```bash
# 检查证书有效期
openssl x509 -in nginx/ssl/cert.pem -noout -dates

# 检查证书和密钥匹配
openssl x509 -noout -modulus -in nginx/ssl/cert.pem | openssl md5
openssl rsa -noout -modulus -in nginx/ssl/key.pem | openssl md5

# 查看 Nginx 错误
docker logs familytree-nginx 2>&1 | grep -i ssl
```

### 6. 磁盘空间不足

```bash
# 清理未使用的 Docker 资源
docker system prune -a

# 清理旧的备份
find ./backups -type f -mtime +30 -delete

# 查看 Docker 数据使用
du -sh /var/lib/docker
```

---

## 性能优化

### 1. 数据库优化

在 `docker-compose.prod.yml` 中添加：

```yaml
db:
  command:
    - "postgres"
    - "-c"
    - "max_connections=100"
    - "-c"
    - "shared_buffers=256MB"
    - "-c"
    - "effective_cache_size=2GB"
```

### 2. Redis 优化

```yaml
redis:
  command: redis-server --maxmemory 512mb --maxmemory-policy allkeys-lru
```

### 3. 应用优化

在 `.env` 中设置：

```bash
DATABASE_POOL_SIZE=50
DATABASE_MAX_OVERFLOW=100
```

---

## 更新部署

### 1. 零停时更新

```bash
# 拉取最新代码
git pull origin main

# 构建新镜像
./deploy.sh build

# 重启服务（零停时）
./deploy.sh restart
```

### 2. 蓝绿部署（备用服务器）

```bash
# 1. 在备用服务器上部署新版本
# 2. 测试新版本
# 3. 更新 DNS 指向备用服务器
# 4. 监控新版本
# 5. 如有问题，快速切回主服务器
```

---

## 支持和联系

### 日志收集

```bash
# 导出日志以供支持团队
./deploy.sh logs > support_logs.txt
docker stats --no-stream >> support_logs.txt
docker ps -a >> support_logs.txt
```

### 常用问题

**Q: 端口已被占用**
A: `sudo lsof -i :80` 查看占用进程

**Q: 内存不足**
A: 增加 swap 空间：`sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile`

**Q: 数据库迁移失败**
A: 手动运行迁移：`docker exec -it familytree-backend alembic upgrade head`

---

## 附录

### A. 端口说明

- `80`: HTTP（重定向到 HTTPS）
- `443`: HTTPS
- `5432`: PostgreSQL（仅内部网络）
- `6379`: Redis（仅内部网络）
- `8002`: 后端 API（仅内部网络）

### B. 目录结构

```
/opt/familytree/backend/
├── src/                 # 源代码
├── tests/               # 测试文件
├── nginx/               # Nginx 配置
│   ├── nginx.conf       # 主配置文件
│   └── ssl/            # SSL 证书
├── backups/             # 备份目录
├── scripts/             # 管理脚本
│   └── backup.sh       # 备份脚本
├── docker-compose.prod.yml # 生产配置
├── .env                 # 环境变量
└── deploy.sh           # 部署脚本
```

### C. 环境变量清单

**生产必需**：
- `POSTGRES_PASSWORD` - 数据库密码
- `JWT_SECRET_KEY` - JWT 签名密钥
- `CORS_ORIGINS` - 允许的域名列表

**生产推荐**：
- `LOG_LEVEL` - INFO 或 WARNING
- `DATABASE_POOL_SIZE` - 连接池大小
- `MAX_FILE_SIZE_MB` - 文件上传限制

---

**文档版本**: 1.0.0
**最后更新**: 2026-04-11
**维护者**: 开发团队

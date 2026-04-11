# 生产环境部署 - 快速入门

## 📋 已创建的文件

1. ✅ **docker-compose.prod.yml** - 生产环境 Docker Compose 配置
2. ✅ **.env.production** - 环境变量模板
3. ✅ **nginx/nginx.conf** - Nginx 反向代理配置
4. ✅ **deploy.sh** - 自动化部署脚本
5. ✅ **DEPLOYMENT.md** - 完整部署文档

## 🚀 快速部署步骤（5 分钟）

### 步骤 1：配置环境变量（1 分钟）

```bash
# 复制环境变量模板
cp .env.production .env

# 编辑配置（必须修改以下值）
nano .env
```

**必须修改的值**：
```bash
POSTGRES_PASSWORD=your_strong_password_here    # 改成强密码
JWT_SECRET_KEY=your_32_char_hex_key            # 改成随机密钥
CORS_ORIGINS=https://yourdomain.com              # 改成你的域名
```

**生成随机密钥**：
```bash
openssl rand -hex 32
```

### 步骤 2：配置域名（1 分钟）

编辑 `nginx/nginx.conf`，找到第 33 行：

```nginx
server_name yourdomain.com www.yourdomain.com;
```

改为你的域名：
```nginx
server_name familytree.example.com www.familytree.example.com;
```

### 步骤 3：获取 SSL 证书（1-2 分钟）

**选项 A：Let's Encrypt（免费）**
```bash
# 安装 Certbot
sudo apt install certbot -y

# 获取证书（停止端口 80 的服务）
sudo systemctl stop nginx  # 如果有 Nginx
sudo certbot certonly --standalone -d yourdomain.com

# 复制证书到项目
mkdir -p nginx/ssl
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
sudo chmod 644 nginx/ssl/*
```

**选项 B：自签名（测试用）**
```bash
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem -out nginx/ssl/cert.pem \
  -subj "/C=CN/ST=State/L=City/O=Organization/CN=yourdomain.com"
```

### 步骤 4：部署应用（1 分钟）

```bash
# 构建并启动
./deploy.sh build && ./deploy.sh start
```

### 步骤 5：验证部署（1 分钟）

```bash
# 检查服务状态
./deploy.sh status

# 检查健康
./deploy.sh health

# 测试 API
curl https://yourdomain.com/health
curl https://yourdomain.com/docs
```

## 🛠️ 部署脚本使用指南

### 可用命令

```bash
./deploy.sh start      # 启动服务
./deploy.sh stop       # 停止服务
./deploy.sh restart    # 重启服务
./deploy.sh logs       # 查看实时日志
./deploy.sh status     # 查看容器状态
./deploy.sh health     # 检查服务健康
./deploy.sh backup     # 备份数据库
./deploy.sh cleanup    # 清理资源
./deploy.sh secret     # 生成 JWT 密钥
./deploy.sh build      # 重新构建镜像
./deploy.sh help       # 显示帮助
```

## 📊 架构说明

```
┌─────────────────────────────────────────┐
│           Nginx (端口 80, 443)       │
│         反向代理 / 负载均衡          │
└────────────┬───────────────────────────┘
             │
    ┌────────┴────────┐
    │               │
┌───▼──┐      ┌──▼──┐
│Backend│  ◄──►│Redis│
│:8002  │      │:6379│
└───────┘      └──────┘
    │
    ▼
┌─────────┐
│PostgreSQL│
│  :5432  │
└─────────┘
```

## 🔐 安全清单

部署前确认：

- [ ] 数据库密码已更改
- [ ] JWT 密钥已生成（32 字符 hex）
- [ ] SSL 证书已配置
- [ ] 域名 DNS 已配置
- [ ] 防火墙端口已开放（80, 443）
- [ ] CORS 来源已设置为实际域名
- [ ] DEBUG=false
- [ ] 日志目录权限正确

## 📝 常用操作

### 查看日志

```bash
# 实时日志
./deploy.sh logs

# 特定服务日志
docker logs -f familytree-backend
docker logs -f familytree-db
docker logs -f familytree-redis

# 最后 100 行
docker logs --tail 100 familytree-backend
```

### 更新部署

```bash
# 拉取最新代码
git pull origin main

# 重启服务（零停时）
./deploy.sh restart
```

### 备份数据

```bash
# 手动备份
./deploy.sh backup
```

### 检查资源

```bash
# 容器资源使用
docker stats

# 磁盘使用
df -h

# 内存使用
free -h
```

## 🚨 故障排查

### 服务无法启动

```bash
# 1. 查看日志
./deploy.sh logs

# 2. 检查配置
docker-compose -f docker-compose.prod.yml config

# 3. 重新构建
./deploy.sh build && ./deploy.sh restart
```

### 数据库连接失败

```bash
# 检查数据库状态
docker ps | grep familytree-db
docker logs familytree-db

# 测试连接
docker exec -it familytree-db psql -U familytree -d familytree
```

### SSL 证书错误

```bash
# 检查证书有效期
openssl x509 -in nginx/ssl/cert.pem -noout -dates

# 查看错误
docker logs familytree-nginx 2>&1 | grep -i ssl
```

## 📱 访问应用

部署完成后，可以通过以下方式访问：

**API 文档**：
```
https://yourdomain.com/docs
```

**健康检查**：
```
https://yourdomain.com/health
```

**API 端点**：
```
https://yourdomain.com/api/v1/health
https://yourdomain.com/api/v1/health/readiness
https://yourdomain.com/api/v1/health/live
```

## 📚 详细文档

完整部署文档请查看：**[DEPLOYMENT.md](./DEPLOYMENT.md)**

包含：
- 详细的前置要求
- 安全配置指南
- 监控和日志设置
- 备份和恢复策略
- 性能优化建议
- 常用问题解决

## 🆘 需要帮助？

如果遇到问题：

1. 查看 **[DEPLOYMENT.md](./DEPLOYMENT.md)** 的故障排查部分
2. 检查日志：`./deploy.sh logs`
3. 运行健康检查：`./deploy.sh health`

---

**祝部署顺利！** 🎉

# 部署指南

本指南涵盖将族谱 SaaS 平台部署到生产环境的完整流程。

## 目录

1. [前置条件](#prerequisites)
2. [环境配置](#environment-setup)
3. [Docker 部署](#docker-deployment)
4. [Kubernetes 部署](#kubernetes-deployment)
5. [数据库迁移](#database-migrations)
6. [监控配置](#monitoring-setup)
7. [回滚流程](#rollback-procedures)
8. [故障排查](#troubleshooting)

## 前置条件

### 必备软件

- Docker 20.10+
- Docker Compose 2.0+
- PostgreSQL 15+
- Redis 6.0+
- Python 3.11+
- Node.js 18+
- Git

### 必备服务

- GitHub/GitLab 代码仓库
- 云服务提供商（AWS、GCP、Azure 或本地机房）
- 域名及 DNS 配置
- SSL/TLS 证书
- 对象存储（AWS S3、GCS 或兼容服务）
- 邮件服务（可选，用于通知）

## 环境配置

### 环境变量

在项目根目录创建 `.env` 文件：

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/familytree
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_MAX_CONNECTIONS=20

# Application
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
SECRET_KEY=your-secret-key-min-32-characters

# JWT
JWT_SECRET_KEY=your-jwt-secret-key-min-32-characters
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
ALLOWED_ORIGINS=https://familytree.com,https://www.familytree.com
ALLOWED_CREDENTIALS=true

# Storage
STORAGE_BACKEND=local  # or s3, gcs, oss
STORAGE_PATH=/data/exports

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@familytree.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=noreply@familytree.com

# API Keys (optional for enterprise users)
ENABLE_API_KEYS=false

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=500

# Monitoring
ENABLE_PROMETHEUS=true
PROMETHEUS_PORT=9090
```

### 生产环境检查清单

部署到生产环境前：

- [ ] 所有环境变量已配置
- [ ] 数据库迁移已执行并验证
- [ ] SSL/TLS 证书已安装
- [ ] DNS 已正确配置
- [ ] 防火墙规则已设置（端口 8000、5432、6379）
- [ ] 监控端点可访问
- [ ] 日志聚合已配置
- [ ] 备份流程已测试
- [ ] CDN 已配置（前端）
- [ ] CDN 缓存已配置（API）
- [ ] 速率限制已配置
- [ ] 安全响应头已启用
- [ ] API 密钥已禁用（除非需要）

## Docker 部署

### 快速开始

1. 克隆仓库：
```bash
git clone https://github.com/tingwing/familyTree.git
cd familyTree
```

2. 配置环境：
```bash
cp .env.example .env
nano .env  # Edit with your values
```

3. 构建并启动服务：
```bash
docker-compose up -d
```

这将启动以下服务：
- PostgreSQL（端口 5432）
- Redis（端口 6379）
- 后端 API（端口 8000）
- 前端（端口 3000）

### Docker Compose 服务

**后端**：
```yaml
backend:
  build:
    context: ./backend
    dockerfile: Dockerfile
  ports:
    - "8000:8000"
  environment:
    - DATABASE_URL=${DATABASE_URL}
    - REDIS_URL=${REDIS_URL}
    - ENVIRONMENT=${ENVIRONMENT}
    - SECRET_KEY=${SECRET_KEY}
  depends_on:
    - postgres
    - redis
  restart: unless-stopped
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
    interval: 30s
    timeout: 10s
    retries: 3
```

**前端**：
```yaml
frontend:
  build:
    context: ./frontend
    dockerfile: Dockerfile
  ports:
    - "3000:80"
  environment:
    - VITE_API_BASE_URL=http://backend:8000/api/v1
  depends_on:
    - backend
  restart: unless-stopped
```

**数据库**：
```yaml
postgres:
  image: postgres:15-alpine
  environment:
    - POSTGRES_USER=${POSTGRES_USER:-familytree}
    - POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-familytree}
    - POSTGRES_DB=${POSTGRES_DB:-familytree}
    - POSTGRES_HOST=${POSTGRES_HOST:-postgres}
  volumes:
    - postgres_data:/var/lib/postgresql/data
  ports:
    - "5432:5432"
  restart: unless-stopped
```

**Redis**：
```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
  restart: unless-stopped
```

### Docker 构建

在本地构建镜像：
```bash
# Backend
docker build -t familytree-backend:latest ./backend

# Frontend
docker build -t familytree-frontend:latest ./frontend
```

### Docker 推送

推送到容器镜像仓库：
```bash
# Tag and push backend
docker tag familytree-backend:latest registry.familytree.com/backend:v1.0.0
docker push registry.familytree.com/backend:v1.0.0

# Tag and push frontend
docker tag familytree-frontend:latest registry.familytree.com/frontend:v1.0.0
docker push registry.familytree.com/frontend:v1.0.0
```

## Kubernetes 部署

### 命名空间与资源

创建命名空间：
```bash
kubectl create namespace familytree
```

### ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: familytree-config
  namespace: familytree
data:
  DATABASE_URL: "postgresql://user:pass@postgres-service:5432/familytree"
  REDIS_URL: "redis://redis-service:6379/0"
  ENVIRONMENT: "production"
```

### Secrets

切勿将密钥提交到 git。请使用 Kubernetes Secrets：

```bash
kubectl create secret generic familytree-secrets \
  --from-literal=jwt-secret=$(openssl rand -base64 32) \
  --from-literal=secret-key=$(openssl rand -base64 32) \
  --from-literal=smtp-password=$(openssl rand -base64 16)
```

### 后端部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: familytree
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: registry.familytree.com/backend:v1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            configMapKeyRef:
              name: familytree-config
              key: DATABASE_URL
        - name: REDIS_URL
          valueFrom:
            configMapKeyRef:
              name: familytree-config
              key: REDIS_URL
        - name: JWT_SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: familytree-secrets
              key: jwt-secret
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: familytree-secrets
              key: secret-key
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health/readiness
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
      restartPolicy: Always
```

### 前端部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: familytree
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: registry.familytree.com/frontend:v1.0.0
        ports:
        - containerPort: 80
        env:
        - name: VITE_API_BASE_URL
          value: "https://api.familytree.com/api/v1"
        resources:
          requests:
            memory: "128Mi"
            cpu: "125m"
          limits:
            memory: "256Mi"
            cpu: "250m"
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 30
          periodSeconds: 10
      restartPolicy: Always
```

### Service 与 Ingress

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend
  namespace: familytree
spec:
  selector:
    app: backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
---
apiVersion: v1
kind: Service
metadata:
  name: frontend
  namespace: familytree
spec:
  selector:
    app: frontend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
  type: ClusterIP
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: familytree-ingress
  namespace: familytree
spec:
  tls:
  - hosts:
    - api.familytree.com
      secretName: familytree-tls
  rules:
  - host: api.familytree.com
    http:
      paths:
      - path: /api
        backend:
          serviceName: backend
          servicePort: 80
      - path: /
        backend:
          serviceName: frontend
          servicePort: 80
```

### HorizontalPodAutoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
  namespace: familytree
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
    scaleUp:
      stabilizationWindowSeconds: 60
```

## 数据库迁移

### 执行迁移

使用 Alembic 执行数据库迁移：

```bash
# Check current version
cd backend
alembic current

# Upgrade to latest
alembic upgrade head

# Or upgrade to specific version
alembic upgrade 001_initial_schema

# Rollback migration
alembic downgrade -1
```

### 生产环境迁移检查清单

- [ ] 迁移前备份数据库
- [ ] 先在预发布环境测试迁移
- [ ] 监控迁移进度
- [ ] 迁移后验证数据完整性
- [ ] 准备好回滚方案
- [ ] 迁移后监控性能
- [ ] 记录所有手动操作步骤

### 自动化迁移

使用 Kubernetes InitContainers 实现自动化迁移：

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: backend
spec:
  initContainers:
  - name: run-migrations
    image: registry.familytree.com/backend:v1.0.0
    command: ["alembic", "upgrade", "head"]
    envFrom:
      - configMapRef:
          name: familytree-config
```

## 监控配置

### Prometheus 指标

应用在 `/metrics` 端点暴露 Prometheus 指标：

```yaml
# Prometheus ConfigMap
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
  namespace: monitoring
data:
  scrape_interval: "15s"
  scrape_timeout: "10s"
---
apiVersion: v1
kind: Service
metadata:
  name: backend
  namespace: familytree
spec:
  selector:
    app: backend
  ports:
  - name: http-metrics
        port: 8000
        protocol: TCP
```

### Grafana 仪表盘

导入预配置的仪表盘：

1. **API 性能**：响应时间、错误率、速率限制
2. **数据库性能**：查询时间、连接池使用率
3. **应用健康**：运行时间、错误率、请求量
4. **业务指标**：活跃用户、创建的族谱数、生成的导出数

### 告警规则

配置以下告警：

```yaml
# High error rate (> 1%)
- alert: HighErrorRate
  expr: |
    rate(http_requests_total{status="error"}[5m])
    / rate(http_requests_total[5m])
    > 0.01
  for: 5m

# API response time > 1s (P95)
- alert: HighResponseTime
  expr: |
    histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
    > 1
  for: 5m

# Database connection pool exhausted
- alert: DatabasePoolExhausted
  expr: |
    pg_stat_database_numbackends{datname="familytree"} < 1
  for: 1m

# Export job stuck > 30 minutes
- alert: StuckExportJob
  expr: |
    time() - export_jobs{status="processing"}_started_at
    > 30 * 60
  for: 5m
```

## 回滚流程

### 数据库回滚

如果迁移失败：

```bash
# Identify failed migration
alembic current
alembic history

# Rollback to previous version
alembic downgrade <version>

# Verify data integrity
psql -U familytree -c "SELECT COUNT(*) FROM family_tree_members;"

# Check application logs
kubectl logs -n familytree deployment/backend --tail=100
```

### 应用回滚

如果部署导致问题：

```bash
# Rollback to previous image
kubectl rollout undo deployment/backend -n familytree

# Or rollback to specific revision
kubectl rollout history deployment/backend -n familytree
kubectl rollout undo deployment/backend --to-revision=<revision> -n familytree

# Monitor rollback
kubectl rollout status deployment/backend -n familytree
```

### 数据恢复

从备份恢复：

```bash
# Restore from pg_dump
psql -U postgres -d familytree < backup_2024_01_01_00_00.sql

# Restore from pg_restore
pg_restore -U postgres -d familytree -f backup.backup

# Verify
psql -U postgres -d familytree -c "\dt"
```

## 故障排查

### 常见问题

#### 1. 数据库连接失败

**症状**：应用无法启动，出现"Connection refused"错误

**解决方案**：
```bash
# Check database pod
kubectl get pods -n familytree -l app=postgres

# Check database logs
kubectl logs -n familytree -l app=postgres --tail=100

# Restart database
kubectl rollout restart deployment/backend -n familytree

# Check connection string
echo $DATABASE_URL
```

#### 2. 内存使用过高

**症状**：Pod 被 OOMKilled，内存消耗过高

**解决方案**：
```bash
# Check pod resources
kubectl top pods -n familytree

# Increase limits in deployment
kubectl patch deployment backend -n familytree -p '{"spec":{"template":{"spec":{"containers":[{"name":"backend","resources":{"limits":{"memory":"1Gi"}}}]}}}}'

# Profile memory usage
kubectl exec -n familytree -it backend -- python -m memory_profiler

# Check for memory leaks
# Review database connection pool size
```

#### 3. API 响应时间过慢

**症状**：P95 响应时间超过 1 秒，出现超时

**解决方案**：
```bash
# Check database queries
kubectl exec -n familytree -it postgres -- psql -U familytree -c "SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Check database indexes
kubectl exec -n familytree -it postgres -- psql -U familytree -c "\d family_tree_members \di"

# Enable query logging
kubectl set env deployment/backend -n familytree --containers=backend -- LOG_LEVEL=DEBUG

# Check N+1 queries
kubectl exec -n familytree -it backend -- python -c "import django.core.handlers; django.core.handlers.connection.queries.get_queries()"

# Optimize slow queries
# Add database indexes
# Implement caching
# Scale horizontally
```

#### 4. 导出任务卡住

**症状**：导出任务处于"processing"状态超过 30 分钟

**解决方案**：
```bash
# Check Celery worker logs
kubectl logs -n familytree -l app=celery-worker --tail=100

# Check if worker is alive
kubectl get pods -n familytree -l app=celery-worker

# Restart stuck worker
kubectl delete pod -n familytree <celery-worker-pod-name>

# Clear stuck tasks
kubectl exec -n familytree -it backend -- python -c "
from backend.tasks.exports import generate_pdf_export
from backend.models.export_job import ExportJob
from backend.db.connection import get_db_session
db = get_db_session()
stuck_jobs = db.query(ExportJob).filter_by(status='processing').all()
for job in stuck_jobs:
    if job.duration_seconds > 1800:  # 30 minutes
        job.mark_failed('Timeout')
        db.commit()
"

# Check Redis connection
kubectl exec -n familytree -it backend -- python -c "
import redis
redis.from_url(os.getenv('REDIS_URL'))
print(redis.ping())
"
```

### 健康检查命令

```bash
# Backend health
curl https://api.familytree.com/health

# Backend readiness
curl https://api.familytree.com/health/readiness

# Backend liveness
curl https://api.familytree.com/health/live

# Detailed health
curl https://api.familytree.com/health/detailed

# With timing
time curl https://api.familytree.com/health

# Check database
curl https://api.familytree.com/health/detailed | jq '.checks.database'
```

### 日志收集

```bash
# Application logs
kubectl logs -n familytree deployment/backend --tail=100 -f

# Follow logs
kubectl logs -n familytree deployment/backend -f

# All pods logs
kubectl logs -n familytree --all-containers=true --tail=100

# Specific time range
kubectl logs -n familytree deployment/backend --since-time=2024-01-01T00:00:00Z --until-time=2024-01-01T01:00:00Z
```

## 安全最佳实践

### 生产环境安全检查清单

- [ ] 环境变量未提交到 git
- [ ] 密钥由 Kubernetes Secrets 管理
- [ ] HTTPS/TLS 已启用
- [ ] 安全响应头已配置
- [ ] 速率限制已启用
- [ ] 输入验证已启用
- [ ] SQL 注入防护（参数化查询）已启用
- [ ] XSS 防护（CSP 响应头）已启用
- [ ] CORS 已正确配置
- [ ] 依赖项定期更新
- [ ] 容器镜像已进行漏洞扫描
- [ ] 定期进行安全审计
- [ ] 访问日志已监控
- [ ] 防火墙规则已审查

### SSL/TLS 配置

```bash
# Generate self-signed cert (for testing)
openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout tls.key -out tls.crt

# Generate CSR
openssl req -new -key tls.key -out tls.csr

# Use Let's Encrypt (for production)
certbot certonly --standalone -d api.familytree.com

# Install certificate in Kubernetes
kubectl create secret tls familytree-tls --cert=tls.crt --key=tls.key
```

### 防火墙规则

```bash
# Allow inbound on specific ports only
- API: 443, 8000
- Database: 5432
- Redis: 6379
- Monitoring: 9090

# Deny all other inbound traffic

# Network policies
kubectl create -f - network-policy.yaml
kubectl apply -f network-policy.yaml
```

## 性能调优

### 数据库调优

```postgresql
# postgresql.conf settings
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 256MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
work_mem = 64MB
max_connections = 200

# Connection pool
pool_size = 20
max_overflow = 10
```

### Redis 调优

```bash
# redis.conf
maxmemory 256mb
maxmemory-policy allkeys-lru
save 900 1
appendonly yes
```

### 应用调优

```bash
# Gunicorn workers (CPU count * 2 + 1)
workers = 9

# Worker threads
threads = 4

# Timeout
timeout = 120
keepalive = 5

# Logging
accesslog = /var/log/gunicorn/access.log
errorlog = /var/log/gunicorn/error.log
loglevel = info
```

## 备份策略

### 数据库备份

```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups/postgresql"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="familytree_$TIMESTAMP.sql"

pg_dump -U postgres -d familytree \
  -h localhost -p 5432 \
  -F c \
  -f $BACKUP_DIR/$BACKUP_FILE \
  --verbose

# Compress backup
gzip $BACKUP_DIR/$BACKUP_FILE

# Remove old backups (keep last 30 days)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

# Upload to S3 (or other storage)
aws s3 cp $BACKUP_DIR/$BACKUP_FILE.gz \
  s3://familytree-backups/$BACKUP_FILE.gz \
  --storage-class STANDARD_IA
```

### 恢复流程

1. 停止应用：`kubectl scale deployment/backend --replicas=0 -n familytree`
2. 从备份恢复数据库
3. 验证数据完整性
4. 启动应用：`kubectl scale deployment/backend --replicas=3 -n familytree`
5. 监控日志和健康检查

## 技术支持

如遇部署问题：
- 文档：https://docs.familytree.com
- GitHub Issues：https://github.com/tingwing/familyTree/issues
- 邮箱：support@familytree.com
- Slack：#familytree-support

## 更新日志

### v1.0.0 (2024-01-10)

- 首次生产环境部署
- Kubernetes 清单配置
- 监控与告警配置完成
- 安全响应头已启用
- 速率限制已实现

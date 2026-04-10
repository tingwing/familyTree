# Deployment Guide

This guide covers deploying the Family Tree SaaS platform to production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Database Migrations](#database-migrations)
6. [Monitoring Setup](#monitoring-setup)
7. [Rollback Procedures](#rollback-procedures)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- Docker 20.10+
- Docker Compose 2.0+
- PostgreSQL 15+
- Redis 6.0+
- Python 3.11+
- Node.js 18+
- Git

### Required Services

- GitHub/GitLab for code repository
- Cloud provider (AWS, GCP, Azure, or on-premises)
- Domain name and DNS configuration
- SSL/TLS certificate
- Object storage (AWS S3, GCS, or compatible)
- Email service (optional, for notifications)

## Environment Setup

### Environment Variables

Create a `.env` file in the project root:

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

### Production Checklist

Before deploying to production:

- [ ] All environment variables configured
- [ ] Database migrations run and verified
- [ ] SSL/TLS certificates installed
- [ ] DNS properly configured
- [ ] Firewall rules set (ports 8000, 5432, 6379)
- [ ] Monitoring endpoints accessible
- [ ] Log aggregation configured
- [ ] Backup procedures tested
- [ ] CDN configured (for frontend)
- [ ] CDN caching configured (for API)
- [ ] Rate limiting configured
- [ ] Security headers enabled
- [ ] API keys disabled (unless required)

## Docker Deployment

### Quick Start

1. Clone the repository:
```bash
git clone https://github.com/tingwing/familyTree.git
cd familyTree
```

2. Configure environment:
```bash
cp .env.example .env
nano .env  # Edit with your values
```

3. Build and start services:
```bash
docker-compose up -d
```

This will start all services:
- PostgreSQL (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Frontend (port 3000)

### Docker Compose Services

**Backend**:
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

**Frontend**:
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

**Database**:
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

**Redis**:
```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
  restart: unless-stopped
```

### Docker Build

Build images locally:
```bash
# Backend
docker build -t familytree-backend:latest ./backend

# Frontend
docker build -t familytree-frontend:latest ./frontend
```

### Docker Push

Push to container registry:
```bash
# Tag and push backend
docker tag familytree-backend:latest registry.familytree.com/backend:v1.0.0
docker push registry.familytree.com/backend:v1.0.0

# Tag and push frontend
docker tag familytree-frontend:latest registry.familytree.com/frontend:v1.0.0
docker push registry.familytree.com/frontend:v1.0.0
```

## Kubernetes Deployment

### Namespace and Resources

Create namespace:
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

Never commit secrets to git. Use Kubernetes secrets:

```bash
kubectl create secret generic familytree-secrets \
  --from-literal=jwt-secret=$(openssl rand -base64 32) \
  --from-literal=secret-key=$(openssl rand -base64 32) \
  --from-literal=smtp-password=$(openssl rand -base64 16)
```

### Backend Deployment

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

### Frontend Deployment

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

### Service and Ingress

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

## Database Migrations

### Running Migrations

Using Alembic to run database migrations:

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

### Production Migration Checklist

- [ ] Backup database before migration
- [ ] Test migrations in staging first
- [ ] Monitor migration progress
- [ ] Verify data integrity after migration
- [ ] Have rollback plan ready
- [ ] Monitor performance after migration
- [ ] Document any manual steps

### Automated Migrations

Use Kubernetes InitContainers for automated migrations:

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

## Monitoring Setup

### Prometheus Metrics

The application exposes Prometheus metrics at `/metrics`:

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

### Grafana Dashboards

Import pre-configured dashboards:

1. **API Performance**: Response times, error rates, rate limits
2. **Database Performance**: Query times, connection pool usage
3. **Application Health**: Uptime, error rates, request volumes
4. **Business Metrics**: Active users, family trees created, exports generated

### Alerting Rules

Configure alerts for:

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

## Rollback Procedures

### Database Rollback

If migration fails:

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

### Application Rollback

If deployment causes issues:

```bash
# Rollback to previous image
kubectl rollout undo deployment/backend -n familytree

# Or rollback to specific revision
kubectl rollout history deployment/backend -n familytree
kubectl rollout undo deployment/backend --to-revision=<revision> -n familytree

# Monitor rollback
kubectl rollout status deployment/backend -n familytree
```

### Data Recovery

From backups:

```bash
# Restore from pg_dump
psql -U postgres -d familytree < backup_2024_01_01_00_00.sql

# Restore from pg_restore
pg_restore -U postgres -d familytree -f backup.backup

# Verify
psql -U postgres -d familytree -c "\dt"
```

## Troubleshooting

### Common Issues

#### 1. Database Connection Failed

**Symptoms**: Application fails to start, "Connection refused" errors

**Solutions**:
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

#### 2. High Memory Usage

**Symptoms**: Pods being OOMKilled, high memory consumption

**Solutions**:
```bash
# Check pod resources
kubectl top pods -n familytree

# Increase limits in deployment
kubectl patch deployment backend -n familytree -p '{"spec":{"template":{"spec":{"containers":[{"name":"backend","resources":{"limits":{"memory":"1Gi"}}}]}}}'

# Profile memory usage
kubectl exec -n familytree -it backend -- python -m memory_profiler

# Check for memory leaks
# Review database connection pool size
```

#### 3. Slow API Response Times

**Symptoms**: P95 response time > 1s, timeouts

**Solutions**:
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

#### 4. Export Jobs Stuck

**Symptoms**: Export jobs in "processing" state > 30 minutes

**Solutions**:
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

### Health Check Commands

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

### Log Collection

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

## Security Best Practices

### Production Security Checklist

- [ ] Environment variables not in git
- [ ] Secrets managed by Kubernetes secrets
- [ ] HTTPS/TLS enabled
- [ ] Security headers configured
- [ ] Rate limiting enabled
- [ ] Input validation enabled
- [ ] SQL injection protection (parameterized queries)
- [ ] XSS protection (CSP headers)
- [ ] CORS properly configured
- [ ] Dependencies regularly updated
- [ ] Container images scanned for vulnerabilities
- [ ] Regular security audits performed
- [ ] Access logs monitored
- [ ] Firewall rules reviewed

### SSL/TLS Configuration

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

### Firewall Rules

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

## Performance Tuning

### Database Tuning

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

### Redis Tuning

```bash
# redis.conf
maxmemory 256mb
maxmemory-policy allkeys-lru
save 900 1
appendonly yes
```

### Application Tuning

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

## Backup Strategy

### Database Backup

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

### Restore Procedure

1. Stop application: `kubectl scale deployment/backend --replicas=0 -n familytree`
2. Restore database from backup
3. Verify data integrity
4. Start application: `kubectl scale deployment/backend --replicas=3 -n familytree`
5. Monitor logs and health checks

## Support

For deployment issues:
- Documentation: https://docs.familytree.com
- GitHub Issues: https://github.com/tingwing/familyTree/issues
- Email: support@familytree.com
- Slack: #familytree-support

## Changelog

### v1.0.0 (2024-01-10)

- Initial production deployment
- Kubernetes manifests
- Monitoring and alerting configured
- Security headers enabled
- Rate limiting implemented

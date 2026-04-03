# Deployment Guide

## Overview

This guide covers deploying XTwin Agent for 24/7 operation in production environments. We'll cover multiple deployment options from simple cloud platforms to advanced Kubernetes setups.

## Deployment Options

### Option 1: Fly.io (Recommended for Simplicity)

**Best for**: Small to medium deployments, quick setup

**Pros**:
- Simple deployment process
- Global edge network
- Built-in PostgreSQL
- Automatic SSL
- Cost-effective

**Cost**: ~$20-50/month

#### Setup Steps

1. **Install Fly CLI**:
```bash
curl -L https://fly.io/install.sh | sh
```

2. **Login**:
```bash
fly auth login
```

3. **Initialize Project**:
```bash
cd xtwin-agent
fly launch
```

4. **Configure fly.toml**:
```toml
app = "xtwin-agent"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8000"
  ENVIRONMENT = "production"

[[services]]
  internal_port = 8000
  protocol = "tcp"

  [[services.ports]]
    port = 80
    handlers = ["http"]

  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]

[services.concurrency]
  type = "connections"
  hard_limit = 25
  soft_limit = 20

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 1024
```

5. **Create PostgreSQL**:
```bash
fly postgres create --name xtwin-db
fly postgres attach xtwin-db
```

6. **Create Redis**:
```bash
fly redis create --name xtwin-redis
```

7. **Set Secrets**:
```bash
fly secrets set OPENAI_API_KEY=sk-...
fly secrets set TWITTER_API_KEY=...
fly secrets set TWITTER_API_SECRET=...
fly secrets set DATABASE_ENCRYPTION_KEY=...
```

8. **Deploy**:
```bash
fly deploy
```

9. **Scale Workers**:
```bash
# API service
fly scale count 2

# Worker service
fly scale count 1 --process-group worker
```

### Option 2: Railway

**Best for**: Developers wanting GitHub integration

**Pros**:
- GitHub auto-deploy
- Simple UI
- Built-in databases
- Fair pricing

**Cost**: ~$20-40/month

#### Setup Steps

1. **Install Railway CLI**:
```bash
npm install -g @railway/cli
```

2. **Login**:
```bash
railway login
```

3. **Initialize**:
```bash
railway init
```

4. **Add Services**:
```bash
# Add PostgreSQL
railway add postgresql

# Add Redis
railway add redis
```

5. **Configure Environment**:
```bash
railway variables set OPENAI_API_KEY=sk-...
railway variables set TWITTER_API_KEY=...
```

6. **Deploy**:
```bash
railway up
```

### Option 3: AWS (Production Scale)

**Best for**: Large deployments, enterprise needs

**Pros**:
- Maximum control
- Scalability
- Enterprise features
- Compliance options

**Cost**: ~$100-500/month

#### Architecture

```
┌─────────────────────────────────────────────┐
│              Application Load Balancer       │
└─────────────────┬───────────────────────────┘
                  │
    ┌─────────────┴─────────────┐
    │                           │
┌───▼────┐                 ┌────▼───┐
│  ECS   │                 │  ECS   │
│ Task 1 │                 │ Task 2 │
└───┬────┘                 └────┬───┘
    │                           │
    └─────────────┬─────────────┘
                  │
    ┌─────────────┴─────────────┐
    │                           │
┌───▼────┐                 ┌────▼───┐
│  RDS   │                 │ ElastiCache│
│Postgres│                 │  Redis  │
└────────┘                 └─────────┘
```

#### Setup Steps

1. **Create VPC and Subnets**:
```bash
aws ec2 create-vpc --cidr-block 10.0.0.0/16
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.1.0/24
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.2.0/24
```

2. **Create RDS PostgreSQL**:
```bash
aws rds create-db-instance \
  --db-instance-identifier xtwin-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.4 \
  --master-username admin \
  --master-user-password <password> \
  --allocated-storage 20
```

3. **Create ElastiCache Redis**:
```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id xtwin-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

4. **Create ECR Repository**:
```bash
aws ecr create-repository --repository-name xtwin-agent
```

5. **Build and Push Docker Image**:
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build
docker build -t xtwin-agent .

# Tag
docker tag xtwin-agent:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/xtwin-agent:latest

# Push
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/xtwin-agent:latest
```

6. **Create ECS Cluster**:
```bash
aws ecs create-cluster --cluster-name xtwin-cluster
```

7. **Create Task Definition**:
```json
{
  "family": "xtwin-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/xtwin-agent:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "ENVIRONMENT", "value": "production"}
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:xxx:secret:openai-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/xtwin-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "api"
        }
      }
    }
  ]
}
```

8. **Create ECS Service**:
```bash
aws ecs create-service \
  --cluster xtwin-cluster \
  --service-name xtwin-api \
  --task-definition xtwin-agent \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Option 4: DigitalOcean

**Best for**: Mid-size deployments, balance of simplicity and control

**Cost**: ~$30-80/month

#### Setup Steps

1. **Create Droplet**:
```bash
doctl compute droplet create xtwin-agent \
  --size s-2vcpu-4gb \
  --image docker-20-04 \
  --region nyc1
```

2. **Install Docker Compose**:
```bash
ssh root@<droplet-ip>
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose
```

3. **Deploy with Docker Compose**:
```yaml
version: '3.8'

services:
  api:
    image: xtwin-agent:latest
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: always

  worker:
    image: xtwin-agent:latest
    command: celery -A tasks worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: always

  beat:
    image: xtwin-agent:latest
    command: celery -A tasks beat --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: always

  postgres:
    image: pgvector/pgvector:pg15
    environment:
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=xtwin
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - api
    restart: always

volumes:
  postgres_data:
  redis_data:
```

## Docker Configuration

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Default command
CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### docker-compose.yml (Development)

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - TWITTER_API_KEY=${TWITTER_API_KEY}
      - TWITTER_API_SECRET=${TWITTER_API_SECRET}
    volumes:
      - .:/app
    depends_on:
      - postgres
      - redis
    command: uvicorn main:app --reload --host 0.0.0.0 --port 8000

  worker:
    build: .
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - .:/app
    depends_on:
      - postgres
      - redis
    command: celery -A tasks worker --loglevel=info

  beat:
    build: .
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    volumes:
      - .:/app
    depends_on:
      - postgres
      - redis
    command: celery -A tasks beat --loglevel=info

  postgres:
    image: pgvector/pgvector:pg15
    environment:
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=xtwin
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

## Environment Variables

### Required Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
DATABASE_ENCRYPTION_KEY=<32-byte-hex-key>

# Redis
REDIS_URL=redis://host:6379

# OpenAI
OPENAI_API_KEY=sk-...

# Twitter (if using app-level auth)
TWITTER_API_KEY=...
TWITTER_API_SECRET=...
TWITTER_BEARER_TOKEN=...

# Application
ENVIRONMENT=production
SECRET_KEY=<random-secret-key>
API_BASE_URL=https://api.xtwin.app

# Optional
SENTRY_DSN=https://...
LOG_LEVEL=INFO
```

### Secrets Management

**AWS Secrets Manager**:
```bash
aws secretsmanager create-secret \
  --name xtwin/openai-key \
  --secret-string "sk-..."
```

**HashiCorp Vault**:
```bash
vault kv put secret/xtwin \
  openai_key=sk-... \
  twitter_key=...
```

**Doppler**:
```bash
doppler setup
doppler secrets set OPENAI_API_KEY=sk-...
doppler run -- python main.py
```

## Database Migrations

### Alembic Setup

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head
```

### Migration Script

```python
# alembic/versions/001_initial_schema.py
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

def upgrade():
    # Create extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('username', sa.String(255), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create style_samples table with vector column
    op.create_table(
        'style_samples',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('text', sa.TEXT(), nullable=False),
        sa.Column('embedding', Vector(1536)),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create index
    op.execute('''
        CREATE INDEX ON style_samples 
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    ''')

def downgrade():
    op.drop_table('style_samples')
    op.drop_table('users')
    op.execute('DROP EXTENSION vector')
```

## Monitoring & Logging

### Logging Configuration

```python
# logging_config.py
import logging
import structlog

def setup_logging():
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
```

### Sentry Integration

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.celery import CeleryIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[
        FastApiIntegration(),
        CeleryIntegration()
    ],
    traces_sample_rate=0.1,
    environment=os.getenv("ENVIRONMENT", "production")
)
```

### Health Checks

```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "celery": await check_celery()
    }
    
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "checks": checks
    }

async def check_database():
    try:
        await db.fetchval("SELECT 1")
        return True
    except:
        return False

async def check_redis():
    try:
        redis.ping()
        return True
    except:
        return False
```

## Backup & Recovery

### Database Backups

```bash
# Automated daily backups
0 2 * * * pg_dump -h localhost -U postgres xtwin | gzip > /backups/xtwin_$(date +\%Y\%m\%d).sql.gz

# Retention: Keep 30 days
find /backups -name "xtwin_*.sql.gz" -mtime +30 -delete
```

### Restore Process

```bash
# Restore from backup
gunzip -c /backups/xtwin_20260310.sql.gz | psql -h localhost -U postgres xtwin
```

## Scaling Strategies

### Horizontal Scaling

**API Layer**:
- Add more API instances behind load balancer
- Use session affinity if needed

**Worker Layer**:
- Scale Celery workers based on queue depth
- Monitor with Flower

**Database**:
- Read replicas for analytics queries
- Connection pooling (PgBouncer)

### Vertical Scaling

**When to scale up**:
- CPU usage consistently >70%
- Memory usage >80%
- Database connections maxed out

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Secrets stored securely
- [ ] Database migrations applied
- [ ] SSL certificates installed
- [ ] Health checks configured
- [ ] Monitoring enabled
- [ ] Logging configured
- [ ] Backups automated
- [ ] Rate limits configured
- [ ] Error tracking enabled
- [ ] Load testing completed
- [ ] Documentation updated

## Troubleshooting

### Common Issues

**Workers not processing tasks**:
```bash
# Check Celery status
celery -A tasks inspect active

# Restart workers
docker-compose restart worker
```

**Database connection errors**:
```bash
# Check connections
SELECT count(*) FROM pg_stat_activity;

# Kill idle connections
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle';
```

**High memory usage**:
```bash
# Check container stats
docker stats

# Restart services
docker-compose restart
```

---

This deployment guide provides multiple options for running XTwin Agent reliably in production, from simple cloud platforms to enterprise-grade infrastructure.

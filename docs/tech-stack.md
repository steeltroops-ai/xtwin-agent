# Technology Stack

## Overview

XTwin Agent is built on a modern Python-based stack optimized for AI agent orchestration, real-time data processing, and reliable 24/7 operation. All technologies are production-ready and widely adopted in the industry.

## Core Technologies

### Programming Language

**Python 3.11+**
- Primary language for all components
- Excellent AI/ML ecosystem
- Strong async support
- Type hints for code quality
- Rich library ecosystem

**Why Python**:
- LangChain/LangGraph native support
- Best-in-class AI libraries
- Rapid development cycle
- Strong community support

## AI & Machine Learning Stack

### Language Models

**Cerebras Cloud API (Llama 3.1)**
- Primary LLM for content generation
- Models: llama3.1-8b, llama3.1-70b
- API: OpenAI-compatible REST API
- Cost: Significantly lower than OpenAI
- Speed: Fast inference
- Use cases: Tweet writing, reply generation, content editing

**OpenAI (Embeddings Only)**
- Embedding model: text-embedding-3-small
- Dimensions: 1536
- Cost: $0.00002 per 1K tokens
- Use cases: Style learning, similarity search, vector storage

### Agent Orchestration

**Custom Multi-Agent System**
- Research agent for trend discovery
- Writing agent for content generation
- Editor agent for quality control
- Built on Cerebras Cloud API
- Stateful workflows with database persistence

### Image Generation

**Primary: OpenAI DALL-E 3**
```bash
pip install openai
```
- API-based, no infrastructure needed
- Cost: $0.040-0.080 per image
- Quality: High
- Speed: 10-30 seconds
- Use case: Concept art, illustrations

**Note**: DALL-E 3 API will be deprecated May 12, 2026. Migration plan:
- Transition to Stable Diffusion or alternative
- Monitor OpenAI announcements for replacement

**Alternative: Stable Diffusion XL**
```bash
pip install diffusers torch
```
- Open source, self-hosted
- Cost: GPU compute only (~$0.01 per image on cloud)
- Quality: Excellent with fine-tuning
- Speed: 5-15 seconds (on GPU)
- Use case: Custom styles, high volume

**Hosted Options**:
- **Replicate**: Pay-per-use API
- **RunPod**: GPU rental
- **Modal**: Serverless GPU

**Image Search APIs**:
```bash
pip install requests
```
- Unsplash API (free tier: 50 requests/hour)
- Pexels API (free tier: 200 requests/hour)
- Google Custom Search API (100 queries/day free)

## Backend Framework

**FastAPI 0.110+**
```bash
pip install fastapi uvicorn[standard]
```

**Features**:
- Async/await native support
- Automatic OpenAPI documentation
- Type validation with Pydantic
- High performance (comparable to Node.js)
- WebSocket support

**Production Server**:
```bash
pip install gunicorn
```
- Gunicorn with Uvicorn workers
- Multi-process for CPU utilization
- Graceful shutdown
- Health checks

**Configuration**:
```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

## Task Queue & Scheduling

**Celery 5.3+**
```bash
pip install celery
```

**Features**:
- Distributed task execution
- Retry logic
- Task prioritization
- Result backend
- Monitoring tools

**Celery Beat**
```bash
pip install celery[beat]
```
- Periodic task scheduler
- Cron-like scheduling
- Dynamic schedule updates

**Message Broker: Redis 7+**
```bash
pip install redis
```

**Why Redis**:
- Fast message passing
- Built-in pub/sub
- Persistence options
- Simple deployment

**Alternative**: RabbitMQ (more features, more complex)

## Database Stack

### Primary Database

**PostgreSQL 15+**
```bash
# Via Docker or cloud provider
```

**Features**:
- ACID compliance
- JSON support
- Full-text search
- Robust indexing
- Proven reliability

**Python Driver**:
```bash
pip install psycopg2-binary
# or
pip install asyncpg  # for async
```

**ORM**:
```bash
pip install sqlalchemy alembic
```
- SQLAlchemy 2.0+ for ORM
- Alembic for migrations
- Type-safe queries

### Vector Database

**pgvector Extension**
```sql
CREATE EXTENSION vector;
```

**Features**:
- Native PostgreSQL extension
- No separate database needed
- Efficient similarity search
- Supports multiple distance metrics (L2, cosine, inner product)

**Python Integration**:
```bash
pip install pgvector
```

**Why pgvector over dedicated vector DBs**:
- Simpler architecture (one database)
- Lower operational overhead
- Sufficient performance for <1M vectors
- ACID guarantees
- Familiar SQL interface

**Alternatives** (if scale requires):
- Pinecone (managed, expensive)
- Weaviate (self-hosted, complex)
- Qdrant (modern, good performance)

### Cache Layer

**Redis 7+**
```bash
pip install redis
```

**Use Cases**:
- API rate limit counters
- Session storage
- Trend data cache (TTL: 30 min)
- Celery message broker
- Real-time metrics

**Configuration**:
- Persistence: RDB + AOF
- Eviction policy: allkeys-lru
- Max memory: 2GB (adjust based on load)

## Twitter Integration

**Tweepy 4.14+**
```bash
pip install tweepy
```

**Features**:
- Twitter API v2 support
- OAuth 1.0a authentication
- Rate limit handling
- Streaming API
- Pagination helpers

**API Access Requirements**:
- Twitter Developer Account (Free tier available)
- API Key and Secret
- Access Token and Secret
- Bearer Token (for some endpoints)

**Rate Limits** (Free/Basic tier):
- Tweet creation: 300 per 3 hours
- User lookup: 300 per 15 minutes
- Timeline: 180 per 15 minutes

**Recommended Tier**: Basic ($100/month)
- 10,000 tweets per month
- Better rate limits
- More reliable for automation

## Additional APIs & Services

### Trend Detection

**Twitter Trends API**
- Via Tweepy
- Free with developer account

**Reddit API**
```bash
pip install praw
```
- PRAW (Python Reddit API Wrapper)
- Free tier: 60 requests/minute

**Hacker News API**
```bash
pip install requests
```
- Public API, no auth required
- Real-time feed of top stories

**News API**
```bash
pip install newsapi-python
```
- Free tier: 100 requests/day
- 500 requests/day: $449/month

**Google Trends**
```bash
pip install pytrends
```
- Unofficial API
- No authentication required
- Rate limited

### Content Enhancement

**Grammar/Style Checking**
```bash
pip install language-tool-python
```
- LanguageTool integration
- Grammar and style suggestions
- Free and open source

**Sentiment Analysis**
```bash
pip install transformers
```
- Hugging Face transformers
- Pre-trained sentiment models
- Local inference

## Development Tools

### Code Quality

**Linting & Formatting**
```bash
pip install ruff black isort
```
- Ruff: Fast Python linter
- Black: Code formatter
- isort: Import sorting

**Type Checking**
```bash
pip install mypy
```
- Static type checking
- Catch errors before runtime

### Testing

**Testing Framework**
```bash
pip install pytest pytest-asyncio pytest-cov
```
- pytest: Test framework
- pytest-asyncio: Async test support
- pytest-cov: Coverage reporting

**Mocking**
```bash
pip install pytest-mock responses
```
- Mock external APIs
- Test without real API calls

### Environment Management

**Python Environment**
```bash
pip install poetry
# or
pip install pipenv
```
- Poetry: Modern dependency management
- Pipenv: Alternative option

**Environment Variables**
```bash
pip install python-dotenv
```
- Load .env files
- Manage configuration

## Deployment Stack

### Containerization

**Docker**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "main:app", "--worker-class", "uvicorn.workers.UvicornWorker"]
```

**Docker Compose**
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
  worker:
    build: .
    command: celery -A tasks worker
  beat:
    build: .
    command: celery -A tasks beat
  postgres:
    image: pgvector/pgvector:pg15
  redis:
    image: redis:7-alpine
```

### Cloud Platforms

**Option 1: Fly.io** (Recommended for simplicity)
```bash
pip install flyctl
```
- Easy deployment
- Global edge network
- Built-in PostgreSQL
- Cost: ~$20-50/month

**Option 2: AWS**
- ECS/Fargate for containers
- RDS for PostgreSQL
- ElastiCache for Redis
- S3 for storage
- Cost: ~$50-150/month

**Option 3: Railway**
```bash
npm install -g @railway/cli
```
- GitHub integration
- One-click PostgreSQL
- Simple pricing
- Cost: ~$20-40/month

**Option 4: DigitalOcean**
- App Platform for containers
- Managed PostgreSQL
- Managed Redis
- Cost: ~$30-80/month

### Monitoring & Logging

**Application Monitoring**
```bash
pip install sentry-sdk
```
- Sentry for error tracking
- Free tier: 5K events/month

**Logging**
```bash
pip install structlog
```
- Structured logging
- JSON output for parsing

**Metrics**
```bash
pip install prometheus-client
```
- Prometheus metrics
- Grafana for visualization

**APM** (Optional)
- New Relic (paid)
- Datadog (paid)
- Elastic APM (open source)

## Infrastructure as Code

**Terraform** (Optional)
```bash
brew install terraform
```
- Infrastructure provisioning
- Multi-cloud support
- State management

## Security Tools

**Secrets Management**
```bash
pip install cryptography
```
- Encrypt sensitive data
- Secure credential storage

**Environment Secrets**
- AWS Secrets Manager
- HashiCorp Vault
- Doppler
- Environment variables (development)

## Cost Estimation

### Monthly Operating Costs (Single User)

| Service | Cost |
|---------|------|
| OpenAI API (GPT-4) | $10-30 |
| Image Generation | $5-15 |
| Cloud Hosting | $20-50 |
| Database | $5-15 |
| Twitter API | $0-100 |
| Monitoring | $0-10 |
| **Total** | **$40-220/month** |

### Scaling Costs (100 Users)

| Service | Cost |
|---------|------|
| OpenAI API | $500-1500 |
| Image Generation | $200-500 |
| Cloud Hosting | $200-500 |
| Database | $50-150 |
| Twitter API | $0 (user-provided) |
| Monitoring | $50-100 |
| **Total** | **$1000-2750/month** |

## Development Environment Setup

### Minimum Requirements
- Python 3.11+
- 8GB RAM
- 20GB disk space
- Internet connection

### Recommended Setup
- Python 3.11+
- 16GB RAM
- 50GB SSD
- GPU (for local image generation)

### Quick Start
```bash
# Clone repository
git clone https://github.com/yourusername/xtwin-agent
cd xtwin-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Initialize database
alembic upgrade head

# Run development server
uvicorn main:app --reload

# Run worker (separate terminal)
celery -A tasks worker --loglevel=info

# Run scheduler (separate terminal)
celery -A tasks beat --loglevel=info
```

## Technology Decision Matrix

| Requirement | Technology | Alternative | Reason |
|-------------|-----------|-------------|---------|
| Language | Python 3.11+ | Node.js | AI ecosystem |
| LLM | OpenAI GPT-4 | Claude 3.5 | Best quality |
| Agent Framework | LangGraph | CrewAI | Production-ready |
| Backend | FastAPI | Flask | Async support |
| Database | PostgreSQL | MySQL | pgvector support |
| Vector DB | pgvector | Pinecone | Simplicity |
| Cache | Redis | Memcached | Feature-rich |
| Queue | Celery | RQ | Mature ecosystem |
| Image Gen | DALL-E 3 | Stable Diffusion | Ease of use |
| Twitter API | Tweepy | Requests | Purpose-built |
| Deployment | Fly.io | AWS | Simplicity |

---

This stack provides a balance of power, simplicity, and cost-effectiveness for building and operating autonomous social media agents at scale.

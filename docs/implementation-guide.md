# Implementation Guide

## Overview

This guide provides a step-by-step walkthrough for implementing XTwin Agent from scratch. Follow these phases to build a production-ready autonomous Twitter agent system.

## Prerequisites

### Required Knowledge
- Python 3.11+ programming
- FastAPI or similar web frameworks
- PostgreSQL database management
- Docker and containerization
- React/TypeScript (for frontend)
- Basic AI/ML concepts
- Twitter API experience

### Required Accounts
- GitHub account (code hosting)
- OpenAI account (GPT-4 API access)
- Twitter Developer account (API access)
- Cloud provider account (AWS/Fly.io/Railway)
- Domain name (optional but recommended)

### Development Environment
- Python 3.11+
- Node.js 20+ (for frontend)
- Docker Desktop
- PostgreSQL 15+
- Redis 7+
- Git
- Code editor (VS Code recommended)

## Phase 1: Project Setup (Week 1)

### 1.1 Initialize Repository

```bash
# Create project directory
mkdir xtwin-agent
cd xtwin-agent

# Initialize git
git init
git branch -M main

# Create directory structure
mkdir -p backend/{app,tests,alembic}
mkdir -p frontend/{src,public}
mkdir -p docs
mkdir -p infrastructure

# Create .gitignore
cat > .gitignore << EOF
__pycache__/
*.py[cod]
*$py.class
.env
.venv/
venv/
node_modules/
dist/
build/
*.log
.DS_Store
EOF
```

### 1.2 Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Create requirements.txt
cat > requirements.txt << EOF
# Web Framework
fastapi==0.110.0
uvicorn[standard]==0.27.1
gunicorn==21.2.0

# Database
psycopg2-binary==2.9.9
asyncpg==0.29.0
sqlalchemy==2.0.27
alembic==1.13.1
pgvector==0.2.5

# Redis
redis==5.0.1
celery==5.3.6

# AI/ML
openai==1.12.0
anthropic==0.18.1
langchain==0.1.9
langgraph==0.0.26
sentence-transformers==2.5.1

# Twitter
tweepy==4.14.0

# Utilities
python-dotenv==1.0.1
pydantic==2.6.1
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
aiofiles==23.2.1

# Monitoring
sentry-sdk==1.40.5
structlog==24.1.0

# Testing
pytest==8.0.1
pytest-asyncio==0.23.5
httpx==0.26.0
EOF

# Install dependencies
pip install -r requirements.txt
```

### 1.3 Database Setup

```bash
# Start PostgreSQL with pgvector
docker run -d \
  --name xtwin-postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=xtwin \
  -p 5432:5432 \
  pgvector/pgvector:pg15

# Start Redis
docker run -d \
  --name xtwin-redis \
  -p 6379:6379 \
  redis:7-alpine
```

### 1.4 Environment Configuration

```bash
# Create .env file
cat > .env << EOF
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/xtwin
DATABASE_ENCRYPTION_KEY=your-32-byte-hex-key-here

# Redis
REDIS_URL=redis://localhost:6379

# OpenAI
OPENAI_API_KEY=sk-your-key-here

# Twitter (optional for development)
TWITTER_API_KEY=your-key
TWITTER_API_SECRET=your-secret

# Application
ENVIRONMENT=development
SECRET_KEY=your-secret-key-here
API_BASE_URL=http://localhost:8000

# Logging
LOG_LEVEL=INFO
EOF
```

## Phase 2: Core Backend (Weeks 2-4)

### 2.1 Database Schema

```bash
# Initialize Alembic
alembic init alembic

# Create initial migration
alembic revision -m "initial_schema"
```

Edit `alembic/versions/001_initial_schema.py`:

```python
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

def upgrade():
    # Create extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('username', sa.String(255), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('twitter_user_id', sa.String(255)),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username'),
        sa.UniqueConstraint('email')
    )
    
    # User credentials table
    op.create_table(
        'user_credentials',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('api_key_encrypted', sa.TEXT(), nullable=False),
        sa.Column('api_secret_encrypted', sa.TEXT(), nullable=False),
        sa.Column('access_token_encrypted', sa.TEXT(), nullable=False),
        sa.Column('access_secret_encrypted', sa.TEXT(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Style samples table with vector embeddings
    op.create_table(
        'style_samples',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('text', sa.TEXT(), nullable=False),
        sa.Column('tone', sa.String(50)),
        sa.Column('topics', sa.ARRAY(sa.String())),
        sa.Column('engagement_rate', sa.Float()),
        sa.Column('embedding', Vector(1536)),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create vector index
    op.execute('''
        CREATE INDEX ON style_samples 
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    ''')

def downgrade():
    op.drop_table('style_samples')
    op.drop_table('user_credentials')
    op.drop_table('users')
    op.execute('DROP EXTENSION vector')
```

Run migration:
```bash
alembic upgrade head
```

### 2.2 FastAPI Application Structure

Create `app/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sentry_sdk

# Initialize Sentry (optional)
if os.getenv("SENTRY_DSN"):
    sentry_sdk.init(dsn=os.getenv("SENTRY_DSN"))

app = FastAPI(
    title="XTwin Agent API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Include routers
from app.routers import auth, users, tweets, config, style, analytics

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(tweets.router, prefix="/api/v1/tweets", tags=["tweets"])
app.include_router(config.router, prefix="/api/v1/config", tags=["config"])
app.include_router(style.router, prefix="/api/v1/style", tags=["style"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 2.3 Authentication System

Create `app/routers/auth.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/signup")
async def signup(email: str, username: str, password: str):
    # Hash password
    password_hash = pwd_context.hash(password)
    
    # Create user in database
    user = await db.create_user(email, username, password_hash)
    
    # Generate token
    token = create_access_token({"sub": str(user.id)})
    
    return {"access_token": token, "token_type": "bearer"}

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Verify credentials
    user = await db.get_user_by_email(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token
    token = create_access_token({"sub": str(user.id)})
    
    return {"access_token": token, "token_type": "bearer"}

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401)
        return await db.get_user(user_id)
    except JWTError:
        raise HTTPException(status_code=401)
```

### 2.4 Twitter Integration

Create `app/services/twitter.py`:

```python
import tweepy
from app.services.encryption import decrypt_credential

class TwitterClient:
    def __init__(self, user_credentials):
        # Decrypt credentials
        api_key = decrypt_credential(user_credentials.api_key_encrypted)
        api_secret = decrypt_credential(user_credentials.api_secret_encrypted)
        access_token = decrypt_credential(user_credentials.access_token_encrypted)
        access_secret = decrypt_credential(user_credentials.access_secret_encrypted)
        
        # Initialize Tweepy client
        self.client = tweepy.Client(
            consumer_key=api_key,
            consumer_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_secret
        )
    
    async def post_tweet(self, text: str, media_ids: list = None):
        """Post a tweet"""
        try:
            response = self.client.create_tweet(
                text=text,
                media_ids=media_ids
            )
            return response.data
        except Exception as e:
            logger.error(f"Failed to post tweet: {e}")
            raise
    
    async def get_user_tweets(self, user_id: str, max_results: int = 100):
        """Fetch user's tweets"""
        tweets = self.client.get_users_tweets(
            id=user_id,
            max_results=max_results,
            tweet_fields=['created_at', 'public_metrics']
        )
        return tweets.data
```

## Phase 3: AI Agent System (Weeks 5-8)

### 3.1 LangGraph Agent Setup

Create `app/agents/content_generator.py`:

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, List
import openai

class AgentState(TypedDict):
    user_id: str
    topic: str
    style_context: List[dict]
    draft_tweets: List[str]
    selected_tweet: str
    image_url: str
    quality_score: float

async def research_agent(state: AgentState):
    """Research trending topics"""
    trends = await fetch_trending_topics()
    relevant_trends = filter_by_user_interests(trends, state['user_id'])
    state['topic'] = select_best_topic(relevant_trends)
    return state

async def writing_agent(state: AgentState):
    """Generate tweet drafts"""
    # Retrieve style context
    style_samples = await vector_search(state['user_id'], state['topic'])
    
    # Generate tweets
    prompt = build_generation_prompt(state['topic'], style_samples)
    response = await openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    
    state['draft_tweets'] = parse_tweet_variations(response)
    return state

async def editor_agent(state: AgentState):
    """Review and select best tweet"""
    scores = [evaluate_tweet(tweet) for tweet in state['draft_tweets']]
    best_idx = scores.index(max(scores))
    state['selected_tweet'] = state['draft_tweets'][best_idx]
    state['quality_score'] = scores[best_idx]
    return state

# Build workflow
workflow = StateGraph(AgentState)
workflow.add_node("research", research_agent)
workflow.add_node("write", writing_agent)
workflow.add_node("edit", editor_agent)

workflow.set_entry_point("research")
workflow.add_edge("research", "write")
workflow.add_edge("write", "edit")
workflow.add_edge("edit", END)

app = workflow.compile()
```

### 3.2 Celery Task Queue

Create `app/tasks.py`:

```python
from celery import Celery
from celery.schedules import crontab

celery_app = Celery(
    'xtwin',
    broker=os.getenv('REDIS_URL'),
    backend=os.getenv('REDIS_URL')
)

@celery_app.task
async def generate_content(user_id: str):
    """Generate content for user"""
    # Run agent workflow
    result = await content_generator.run(user_id)
    
    # Store in queue
    await db.add_to_content_queue(user_id, result)

@celery_app.task
async def post_scheduled_tweets():
    """Post tweets that are scheduled"""
    due_tweets = await db.get_due_tweets()
    
    for tweet in due_tweets:
        try:
            await twitter_client.post_tweet(tweet.content)
            await db.mark_tweet_posted(tweet.id)
        except Exception as e:
            logger.error(f"Failed to post tweet: {e}")

# Schedule tasks
celery_app.conf.beat_schedule = {
    'generate-content': {
        'task': 'app.tasks.generate_content',
        'schedule': crontab(minute='*/30')  # Every 30 minutes
    },
    'post-tweets': {
        'task': 'app.tasks.post_scheduled_tweets',
        'schedule': crontab(minute='*/5')  # Every 5 minutes
    }
}
```

## Phase 4: Frontend Development (Weeks 9-10)

### 4.1 React Setup

```bash
cd frontend
npm create vite@latest . -- --template react-ts
npm install

# Install dependencies
npm install \
  @tanstack/react-query \
  react-router-dom \
  zustand \
  axios \
  recharts \
  react-hook-form \
  zod \
  @hookform/resolvers \
  socket.io-client

# Install UI components
npx shadcn-ui@latest init
npx shadcn-ui@latest add button card input label tabs
```

### 4.2 API Client

Create `src/lib/api.ts` (see frontend-dashboard.md for full implementation)

### 4.3 Main Pages

Create dashboard pages (see frontend-dashboard.md for full implementation)

## Phase 5: Testing & Deployment (Weeks 11-12)

### 5.1 Testing

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm run test
```

### 5.2 Docker Setup

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis

  worker:
    build: ./backend
    command: celery -A app.tasks worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis

  beat:
    build: ./backend
    command: celery -A app.tasks beat --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/xtwin
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis

  postgres:
    image: pgvector/pgvector:pg15
    environment:
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=xtwin
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - api

volumes:
  postgres_data:
  redis_data:
```

### 5.3 Deploy to Production

See deployment.md for detailed deployment instructions for various platforms.

## Phase 6: Launch & Iteration

### 6.1 Beta Launch Checklist

- [ ] All core features implemented
- [ ] Tests passing
- [ ] Documentation complete
- [ ] Security audit completed
- [ ] Performance testing done
- [ ] Monitoring configured
- [ ] Backup system in place
- [ ] Support channels ready
- [ ] Pricing page live
- [ ] Terms of service published

### 6.2 User Onboarding

1. Create landing page
2. Set up email campaigns
3. Prepare tutorial videos
4. Write help documentation
5. Set up support system

### 6.3 Monitoring & Iteration

- Monitor error rates
- Track user engagement
- Collect feedback
- Iterate on features
- Optimize performance

## Common Pitfalls & Solutions

### Issue: High OpenAI API Costs

**Solution**:
- Implement aggressive caching
- Use GPT-3.5 for non-critical tasks
- Consider local models for some operations
- Batch requests when possible

### Issue: Twitter Rate Limits

**Solution**:
- Implement conservative rate limiting
- Add exponential backoff
- Monitor usage closely
- Consider Twitter API Pro tier

### Issue: Poor Style Matching

**Solution**:
- Collect more training data
- Improve prompt engineering
- Fine-tune embedding model
- Add user feedback loop

### Issue: Low Engagement

**Solution**:
- A/B test different approaches
- Analyze high-performing content
- Adjust posting times
- Improve image generation

## Next Steps

After completing the MVP:

1. Gather user feedback
2. Analyze usage patterns
3. Identify pain points
4. Prioritize improvements
5. Plan Phase 2 features

## Resources

- **Documentation**: All docs in `/docs` folder
- **API Reference**: `/docs/api-reference.md`
- **Troubleshooting**: `/docs/troubleshooting.md`
- **Community**: Discord/Slack channel
- **Support**: support@xtwin.app

---

This implementation guide provides a clear path from zero to production-ready XTwin Agent. Follow the phases sequentially, test thoroughly, and iterate based on user feedback.

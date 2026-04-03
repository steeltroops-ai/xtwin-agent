# System Architecture

## Architecture Overview

XTwin Agent follows a microservices-inspired architecture with specialized components coordinated through a central orchestration layer. The system is designed for 24/7 operation, fault tolerance, and horizontal scalability.

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        External Data Sources                     │
│  Twitter API │ Reddit API │ HN API │ News API │ Google Trends   │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                         Data Ingestion Layer                     │
│                    (Celery Workers + Schedulers)                 │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                          Storage Layer                           │
│  PostgreSQL (pgvector) │ Redis Cache │ Object Storage (S3)      │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      AI Orchestration Layer                      │
│                    (LangGraph Multi-Agent System)                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Research   │  │   Writing    │  │    Editor    │          │
│  │    Agent     │→ │    Agent     │→ │    Agent     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    Reply     │  │   Decision   │  │    Image     │          │
│  │    Agent     │  │    Agent     │  │   Generator  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                        Application Layer                         │
│                    (FastAPI Backend Services)                    │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      Twitter Integration Layer                   │
│                         (Tweepy Client)                          │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
                        Twitter/X Platform
```

## Component Architecture

### 1. Data Ingestion Layer

**Purpose**: Continuously collect data from external sources to inform content generation.

**Components**:
- **Trend Scanner**: Monitors Twitter trending topics, Reddit hot posts, Hacker News front page
- **News Aggregator**: Pulls articles from News API and RSS feeds
- **Social Listener**: Tracks mentions and interactions with the user's account
- **Mutual Monitor**: Watches tweets from mutual connections

**Technology**:
- Celery workers for parallel data collection
- Celery Beat for scheduled tasks (every 15-30 minutes)
- Redis as message broker
- Rate limiting middleware to respect API limits

**Data Flow**:
```
External APIs → Celery Tasks → Data Validation → Storage → Cache
```

### 2. Storage Layer

**Purpose**: Persist all system data with efficient retrieval capabilities.

**Components**:

#### PostgreSQL Database
Primary relational database storing:
- User profiles and configuration
- Tweet history and metadata
- Interaction logs
- Performance metrics
- Scheduled tasks

**Schema Overview**:
```sql
users (id, username, api_credentials, config, created_at)
tweets (id, user_id, content, media_urls, posted_at, engagement)
style_samples (id, user_id, text, tone, topic, embedding)
interactions (id, user_id, target_user, type, timestamp)
trends (id, topic, source, score, detected_at)
mutuals (id, user_id, mutual_username, last_interaction)
```

#### pgvector Extension
Enables semantic search and style matching:
- Stores embeddings of user's historical tweets
- Enables similarity search for style consistency
- Powers retrieval-augmented generation (RAG)

**Vector Operations**:
```python
# Find similar tweets for style reference
SELECT content, tone 
FROM style_samples 
WHERE user_id = $1 
ORDER BY embedding <-> $2 
LIMIT 5;
```

#### Redis Cache
High-speed cache for:
- Recent trends (TTL: 30 minutes)
- API rate limit counters
- Session data
- Task queue management
- Real-time metrics

#### Object Storage (S3/Compatible)
Stores:
- Generated images
- Downloaded media
- User-uploaded assets
- Backup archives

### 3. AI Orchestration Layer

**Purpose**: Coordinate multiple specialized AI agents to generate authentic content.

**Framework**: LangGraph for stateful multi-agent workflows

**Agent Architecture**:

#### Research Agent
- **Role**: Discover relevant topics and content opportunities
- **Inputs**: Trending data, user interests, recent tweets
- **Outputs**: Ranked list of potential tweet topics
- **Tools**: Web search, trend analysis, relevance scoring

#### Writing Agent
- **Role**: Generate tweet drafts in user's style
- **Inputs**: Topic, style samples, context
- **Outputs**: Multiple tweet variations
- **Tools**: LLM (GPT-4/Claude), RAG system, style templates

#### Editor Agent
- **Role**: Review and refine generated content
- **Inputs**: Draft tweets, quality criteria
- **Outputs**: Polished final tweet
- **Tools**: Grammar check, style consistency, engagement prediction

#### Reply Agent
- **Role**: Generate contextual responses to interactions
- **Inputs**: Original tweet, user profile, conversation history
- **Outputs**: Appropriate reply
- **Tools**: Sentiment analysis, context understanding, tone matching

#### Decision Agent
- **Role**: Determine when and what to post
- **Inputs**: Content queue, posting history, time of day, engagement patterns
- **Outputs**: Posting decisions and timing
- **Tools**: Scheduling algorithm, engagement predictor, rate limiter

#### Image Generator
- **Role**: Create or source visual content
- **Inputs**: Tweet content, visual style preferences
- **Outputs**: Image URL or generated image
- **Tools**: DALL-E/Stable Diffusion, image search APIs, asset library

**Agent Workflow**:
```
Research Agent → Identifies topic
       ↓
Writing Agent → Creates draft
       ↓
Editor Agent → Refines content
       ↓
Image Generator → Adds visual (if needed)
       ↓
Decision Agent → Schedules posting
       ↓
Twitter API → Posts tweet
```

**State Management**:
LangGraph maintains workflow state including:
- Current task progress
- Agent outputs and decisions
- Error handling and retries
- Conversation context

### 4. Application Layer

**Purpose**: Provide API endpoints and business logic.

**Framework**: FastAPI

**Services**:

#### User Management Service
- User registration and authentication
- Configuration management
- API credential storage (encrypted)

#### Content Generation Service
- Trigger content generation workflows
- Manage content queue
- Track generation metrics

#### Posting Service
- Execute scheduled posts
- Handle media uploads
- Track posting history

#### Interaction Service
- Monitor mentions and replies
- Generate and post responses
- Manage mutual relationships

#### Analytics Service
- Track engagement metrics
- Generate performance reports
- Optimize posting strategy

**API Structure**:
```
/api/v1/
  /users/
    POST   /register
    GET    /profile
    PUT    /config
  /content/
    POST   /generate
    GET    /queue
    DELETE /queue/{id}
  /posts/
    GET    /history
    GET    /analytics
  /interactions/
    GET    /mentions
    GET    /mutuals
  /admin/
    GET    /health
    GET    /metrics
```

### 5. Twitter Integration Layer

**Purpose**: Interface with Twitter API v2.

**Library**: Tweepy

**Capabilities**:
- OAuth 1.0a authentication
- Tweet posting (text + media)
- Timeline reading
- User lookup
- Search functionality
- Streaming API for real-time monitoring

**Rate Limit Management**:
```python
# Built-in rate limiting
- Tweets: Max 6-8 per day
- Replies: Max 10 per day
- Likes: Max 20 per day
- Follows: Max 5 per day
```

## Data Flow Patterns

### Content Generation Flow

```
1. Scheduler triggers content generation (every 2-4 hours)
2. Decision Agent checks if posting is appropriate
3. Research Agent fetches current trends
4. Research Agent queries user's recent activity
5. Writing Agent retrieves style samples from pgvector
6. Writing Agent generates 3 tweet variations
7. Editor Agent evaluates and selects best version
8. Image Generator creates/sources visual (if needed)
9. Content stored in queue with scheduled time
10. Posting Service executes at scheduled time
11. Analytics Service tracks engagement
```

### Reply Generation Flow

```
1. Social Listener detects mention/reply
2. System checks if author is mutual
3. If yes, Reply Agent analyzes context
4. Reply Agent generates appropriate response
5. Editor Agent reviews for tone
6. Reply posted with random delay (2-15 minutes)
7. Interaction logged in database
```

### Style Learning Flow

```
1. User uploads historical tweets
2. System processes each tweet:
   - Extract text content
   - Classify tone (reflective, opinion, punchy, etc.)
   - Identify topic
   - Generate embedding via OpenAI
3. Store in style_samples table with pgvector
4. Build style profile:
   - Common phrases
   - Sentence structure patterns
   - Topic preferences
   - Engagement patterns
5. Create system prompt template
6. Validate with test generation
```

## Scalability Considerations

### Horizontal Scaling
- **API Layer**: Multiple FastAPI instances behind load balancer
- **Worker Layer**: Scale Celery workers based on queue depth
- **Database**: Read replicas for analytics queries
- **Cache**: Redis cluster for high availability

### Vertical Scaling
- **AI Inference**: GPU instances for image generation
- **Database**: Increase PostgreSQL resources for large user bases
- **Storage**: Expand object storage as needed

### Multi-Tenancy
- Isolated data per user (user_id foreign keys)
- Separate API credentials per account
- Per-user rate limiting
- Configurable resource allocation

## Security Architecture

### Authentication & Authorization
- JWT tokens for API access
- OAuth 1.0a for Twitter integration
- Encrypted credential storage (AES-256)
- Role-based access control

### Data Protection
- Encryption at rest (database, object storage)
- Encryption in transit (TLS 1.3)
- Secure credential management (environment variables, secrets manager)
- Regular security audits

### Rate Limiting
- Per-user API rate limits
- Global rate limits for external APIs
- Exponential backoff for retries
- Circuit breakers for failing services

## Monitoring & Observability

### Logging
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Centralized log aggregation (ELK stack or CloudWatch)

### Metrics
- System metrics: CPU, memory, disk, network
- Application metrics: Request rate, latency, error rate
- Business metrics: Tweets posted, engagement rate, user growth

### Alerting
- Service health checks
- Error rate thresholds
- Rate limit warnings
- Unusual activity detection

### Tracing
- Distributed tracing for multi-agent workflows
- Request ID propagation
- Performance profiling

## Deployment Architecture

### Container Structure
```
xtwin-agent/
├── api-service (FastAPI)
├── worker-service (Celery workers)
├── scheduler-service (Celery beat)
├── postgres (Database)
├── redis (Cache & queue)
└── nginx (Reverse proxy)
```

### Cloud Deployment Options

#### Option 1: AWS
- ECS/Fargate for containers
- RDS for PostgreSQL
- ElastiCache for Redis
- S3 for object storage
- CloudWatch for monitoring

#### Option 2: Fly.io
- Fly.io apps for services
- Fly Postgres for database
- Upstash Redis for cache
- Tigris for object storage

#### Option 3: Railway
- Railway services for all components
- Built-in PostgreSQL
- Built-in Redis
- Integrated monitoring

## Disaster Recovery

### Backup Strategy
- Database: Daily automated backups, 30-day retention
- Object Storage: Versioning enabled
- Configuration: Version controlled in Git

### Recovery Procedures
- Database restore from backup (RTO: 1 hour)
- Service redeployment from containers (RTO: 15 minutes)
- Data consistency checks post-recovery

### High Availability
- Multi-region deployment for critical users
- Automatic failover for database
- Health checks and auto-restart for services

---

This architecture provides a robust, scalable foundation for autonomous social media agents while maintaining security, reliability, and performance.

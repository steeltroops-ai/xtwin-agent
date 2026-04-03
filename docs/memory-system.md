# Memory System

## Overview

The Memory System stores and retrieves user style, tweet history, interaction patterns, and contextual information to maintain consistency and enable continuous learning.

## Architecture

### Storage Layers

1. **PostgreSQL**: Structured data (tweets, users, interactions)
2. **pgvector**: Vector embeddings for semantic search
3. **Redis**: Short-term cache and session data

## Database Schema

### Core Tables

```sql
-- Users and configuration
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(255) UNIQUE NOT NULL,
    twitter_user_id VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- Twitter API credentials (encrypted)
CREATE TABLE user_credentials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    api_key_encrypted TEXT NOT NULL,
    api_secret_encrypted TEXT NOT NULL,
    access_token_encrypted TEXT NOT NULL,
    access_secret_encrypted TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- User configuration
CREATE TABLE user_config (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    max_tweets_per_day INTEGER DEFAULT 6,
    max_replies_per_day INTEGER DEFAULT 10,
    min_hours_between_tweets FLOAT DEFAULT 2.0,
    reply_to_mutuals_only BOOLEAN DEFAULT TRUE,
    topics_whitelist TEXT[],
    topics_blacklist TEXT[],
    preferred_tones TEXT[],
    visual_style VARCHAR(100) DEFAULT 'tech_minimal',
    image_frequency FLOAT DEFAULT 0.4,
    config_json JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tweet history
CREATE TABLE tweets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    twitter_tweet_id VARCHAR(255) UNIQUE,
    content TEXT NOT NULL,
    media_urls TEXT[],
    trend_id UUID REFERENCES trends(id),
    tone VARCHAR(50),
    topics TEXT[],
    posted_at TIMESTAMP,
    likes INTEGER DEFAULT 0,
    retweets INTEGER DEFAULT 0,
    replies INTEGER DEFAULT 0,
    impressions INTEGER DEFAULT 0,
    engagement_rate FLOAT,
    was_generated BOOLEAN DEFAULT TRUE,
    generation_metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Style samples (for RAG)
CREATE TABLE style_samples (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    tone VARCHAR(50),
    topics TEXT[],
    length INTEGER,
    engagement_rate FLOAT,
    embedding vector(1536),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- User interactions
CREATE TABLE interactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    interaction_type VARCHAR(50) NOT NULL, -- 'reply', 'like', 'retweet', 'mention'
    target_user_id VARCHAR(255) NOT NULL,
    target_tweet_id VARCHAR(255),
    our_tweet_id UUID REFERENCES tweets(id),
    content TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Mutuals tracking
CREATE TABLE mutuals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    mutual_twitter_id VARCHAR(255) NOT NULL,
    mutual_username VARCHAR(255) NOT NULL,
    last_interaction_at TIMESTAMP,
    interaction_count INTEGER DEFAULT 0,
    relationship_strength FLOAT DEFAULT 0.5,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, mutual_twitter_id)
);

-- Style profiles
CREATE TABLE user_style_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE UNIQUE,
    avg_length FLOAT,
    length_std FLOAT,
    tone_distribution JSONB,
    topic_preferences JSONB,
    linguistic_patterns JSONB,
    emoji_patterns JSONB,
    hashtag_patterns JSONB,
    engagement_patterns JSONB,
    posting_patterns JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Content queue
CREATE TABLE content_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    media_urls TEXT[],
    tone VARCHAR(50),
    topics TEXT[],
    quality_score FLOAT,
    scheduled_for TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'posted', 'failed', 'cancelled'
    trend_id UUID REFERENCES trends(id),
    generation_metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    posted_at TIMESTAMP
);

-- Trends (from trend engine)
CREATE TABLE trends (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    description TEXT,
    url TEXT,
    source VARCHAR(50) NOT NULL,
    source_score INTEGER,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB
);

-- User-specific trend scores
CREATE TABLE user_trend_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    trend_id UUID REFERENCES trends(id) ON DELETE CASCADE,
    relevance_score FLOAT NOT NULL,
    topic_match_score FLOAT,
    timeliness_score FLOAT,
    engagement_prediction FLOAT,
    was_used BOOLEAN DEFAULT FALSE,
    resulting_engagement FLOAT,
    calculated_at TIMESTAMP DEFAULT NOW()
);

-- Performance analytics
CREATE TABLE analytics_daily (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    tweets_posted INTEGER DEFAULT 0,
    replies_posted INTEGER DEFAULT 0,
    total_likes INTEGER DEFAULT 0,
    total_retweets INTEGER DEFAULT 0,
    total_replies INTEGER DEFAULT 0,
    total_impressions INTEGER DEFAULT 0,
    avg_engagement_rate FLOAT,
    follower_count INTEGER,
    follower_change INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, date)
);

-- Indexes for performance
CREATE INDEX idx_tweets_user_id ON tweets(user_id);
CREATE INDEX idx_tweets_posted_at ON tweets(posted_at DESC);
CREATE INDEX idx_style_samples_user_id ON style_samples(user_id);
CREATE INDEX idx_style_samples_embedding ON style_samples USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_interactions_user_id ON interactions(user_id);
CREATE INDEX idx_mutuals_user_id ON mutuals(user_id);
CREATE INDEX idx_content_queue_user_id ON content_queue(user_id);
CREATE INDEX idx_content_queue_scheduled ON content_queue(scheduled_for);
CREATE INDEX idx_trends_detected_at ON trends(detected_at DESC);
CREATE INDEX idx_user_trend_scores_user_id ON user_trend_scores(user_id);
CREATE INDEX idx_user_trend_scores_score ON user_trend_scores(relevance_score DESC);
```

## Vector Memory (pgvector)

### Embedding Storage

Store tweet embeddings for semantic similarity search:

```python
from openai import OpenAI
import asyncpg

class VectorMemory:
    def __init__(self, db_pool, openai_client):
        self.db = db_pool
        self.client = openai_client
    
    async def store_tweet_embedding(
        self,
        user_id: str,
        text: str,
        metadata: dict
    ):
        """Generate and store tweet embedding"""
        
        # Generate embedding
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        embedding = response.data[0].embedding
        
        # Store in database
        await self.db.execute("""
            INSERT INTO style_samples 
            (user_id, text, tone, topics, engagement_rate, embedding, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, user_id, text, metadata.get('tone'), metadata.get('topics'),
            metadata.get('engagement_rate'), embedding, metadata)
    
    async def similarity_search(
        self,
        user_id: str,
        query: str,
        limit: int = 5
    ) -> List[dict]:
        """Find similar tweets using vector similarity"""
        
        # Generate query embedding
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=query
        )
        query_embedding = response.data[0].embedding
        
        # Search for similar tweets
        results = await self.db.fetch("""
            SELECT 
                text,
                tone,
                topics,
                engagement_rate,
                embedding <=> $1 as distance
            FROM style_samples
            WHERE user_id = $2
            ORDER BY embedding <=> $1
            LIMIT $3
        """, query_embedding, user_id, limit)
        
        return [dict(r) for r in results]
```

### Semantic Clustering

Group similar content for pattern analysis:

```python
async def cluster_user_content(user_id: str):
    """Cluster user's tweets by semantic similarity"""
    
    # Get all embeddings
    embeddings = await db.fetch("""
        SELECT id, text, embedding
        FROM style_samples
        WHERE user_id = $1
    """, user_id)
    
    # Convert to numpy array
    vectors = np.array([e['embedding'] for e in embeddings])
    
    # Cluster using K-means
    from sklearn.cluster import KMeans
    n_clusters = min(10, len(vectors) // 10)
    kmeans = KMeans(n_clusters=n_clusters)
    labels = kmeans.fit_predict(vectors)
    
    # Analyze clusters
    clusters = {}
    for idx, label in enumerate(labels):
        if label not in clusters:
            clusters[label] = []
        clusters[label].append(embeddings[idx]['text'])
    
    return clusters
```

## Redis Cache Layer

### Cache Strategy

```python
import redis
import json
from datetime import timedelta

class MemoryCache:
    def __init__(self):
        self.redis = redis.Redis(
            host='localhost',
            port=6379,
            decode_responses=True
        )
    
    # User style profile cache
    async def cache_style_profile(self, user_id: str, profile: dict):
        """Cache user style profile"""
        key = f"style_profile:{user_id}"
        self.redis.setex(
            key,
            timedelta(hours=24),
            json.dumps(profile)
        )
    
    async def get_style_profile(self, user_id: str) -> dict:
        """Get cached style profile"""
        key = f"style_profile:{user_id}"
        cached = self.redis.get(key)
        return json.loads(cached) if cached else None
    
    # Recent tweets cache
    async def cache_recent_tweets(self, user_id: str, tweets: List[dict]):
        """Cache recent tweets"""
        key = f"recent_tweets:{user_id}"
        self.redis.setex(
            key,
            timedelta(hours=1),
            json.dumps(tweets)
        )
    
    # Rate limiting
    async def check_rate_limit(
        self,
        user_id: str,
        action: str,
        limit: int,
        window: int
    ) -> bool:
        """Check if action is within rate limit"""
        key = f"rate_limit:{user_id}:{action}"
        current = self.redis.get(key)
        
        if current is None:
            self.redis.setex(key, window, 1)
            return True
        
        if int(current) >= limit:
            return False
        
        self.redis.incr(key)
        return True
    
    # Trend cache
    async def cache_trends(self, trends: List[dict]):
        """Cache trending topics"""
        key = "global_trends"
        self.redis.setex(
            key,
            timedelta(minutes=30),
            json.dumps(trends)
        )
```

## Memory Retrieval Patterns

### Context Window Management

```python
class ContextManager:
    def __init__(self, max_context_tokens: int = 8000):
        self.max_tokens = max_context_tokens
    
    async def build_generation_context(
        self,
        user_id: str,
        topic: str
    ) -> dict:
        """Build context for content generation"""
        
        context = {
            "style_profile": await self.get_style_profile(user_id),
            "similar_tweets": await self.get_similar_tweets(user_id, topic, limit=5),
            "recent_tweets": await self.get_recent_tweets(user_id, limit=10),
            "high_performing_tweets": await self.get_top_tweets(user_id, limit=3),
            "recent_interactions": await self.get_recent_interactions(user_id, limit=5)
        }
        
        # Trim context if too large
        context = self.trim_context(context, self.max_tokens)
        
        return context
    
    def trim_context(self, context: dict, max_tokens: int) -> dict:
        """Trim context to fit token limit"""
        # Implement token counting and trimming logic
        # Priority: style_profile > similar_tweets > high_performing > recent
        pass
```

### Conversation Memory

```python
class ConversationMemory:
    async def store_conversation(
        self,
        user_id: str,
        conversation_id: str,
        messages: List[dict]
    ):
        """Store conversation thread"""
        await db.execute("""
            INSERT INTO conversations (user_id, conversation_id, messages)
            VALUES ($1, $2, $3)
            ON CONFLICT (conversation_id) 
            DO UPDATE SET messages = $3, updated_at = NOW()
        """, user_id, conversation_id, json.dumps(messages))
    
    async def get_conversation_context(
        self,
        conversation_id: str,
        max_messages: int = 10
    ) -> List[dict]:
        """Retrieve conversation history"""
        result = await db.fetchrow("""
            SELECT messages
            FROM conversations
            WHERE conversation_id = $1
        """, conversation_id)
        
        if result:
            messages = json.loads(result['messages'])
            return messages[-max_messages:]
        return []
```

## Memory Optimization

### Embedding Index Optimization

```sql
-- Create IVFFlat index for faster similarity search
CREATE INDEX ON style_samples 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Analyze for better query planning
ANALYZE style_samples;
```

### Data Retention Policy

```python
class DataRetentionManager:
    async def cleanup_old_data(self):
        """Remove old data based on retention policy"""
        
        # Delete old trends (>30 days)
        await db.execute("""
            DELETE FROM trends
            WHERE detected_at < NOW() - INTERVAL '30 days'
        """)
        
        # Archive old tweets (>1 year) to cold storage
        old_tweets = await db.fetch("""
            SELECT * FROM tweets
            WHERE posted_at < NOW() - INTERVAL '1 year'
        """)
        
        if old_tweets:
            await self.archive_to_s3(old_tweets)
            await db.execute("""
                DELETE FROM tweets
                WHERE posted_at < NOW() - INTERVAL '1 year'
            """)
        
        # Keep only top-performing style samples (limit per user)
        await db.execute("""
            DELETE FROM style_samples
            WHERE id NOT IN (
                SELECT id FROM (
                    SELECT id, ROW_NUMBER() OVER (
                        PARTITION BY user_id 
                        ORDER BY engagement_rate DESC NULLS LAST
                    ) as rn
                    FROM style_samples
                ) t
                WHERE rn <= 1000
            )
        """)
```

## Memory Analytics

### Usage Tracking

```python
class MemoryAnalytics:
    async def get_memory_stats(self, user_id: str) -> dict:
        """Get memory usage statistics"""
        
        stats = {
            "total_tweets": await db.fetchval(
                "SELECT COUNT(*) FROM tweets WHERE user_id = $1", user_id
            ),
            "style_samples": await db.fetchval(
                "SELECT COUNT(*) FROM style_samples WHERE user_id = $1", user_id
            ),
            "interactions": await db.fetchval(
                "SELECT COUNT(*) FROM interactions WHERE user_id = $1", user_id
            ),
            "mutuals": await db.fetchval(
                "SELECT COUNT(*) FROM mutuals WHERE user_id = $1", user_id
            ),
            "queued_content": await db.fetchval(
                "SELECT COUNT(*) FROM content_queue WHERE user_id = $1 AND status = 'pending'", user_id
            )
        }
        
        return stats
```

---

The Memory System provides persistent, efficient storage and retrieval of all data needed for authentic content generation and continuous learning.